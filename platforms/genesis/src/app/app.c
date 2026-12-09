#include "app.h"

#include <genesis.h>

#include "../core/input.h"
#include "../core/scenario_sm.h"
#include "../platform/audio_service.h"
#include "../platform/platform.h"
#include "../platform/ui_text.h"
#include "../public_ram/public_ram.h"
#include "../scenarios/scenario.h"
#include "resources.h"
#include "text_table.h"

#ifndef BUILD_ID
#define BUILD_ID "00000000"
#endif

#define ROM_VERSION_STR "v0.1.0"
#define TITLE_IMG_TILE_BASE (UI_FONT_TILE_BASE + 128u)

extern u8 sys05_is_sim_paused(void);
extern u8 demo_scene_get_outcome(void);
extern void demo_scene_set_paused_overlay(u8 paused);

typedef enum
{
    SCREEN_TITLE = 0,
    SCREEN_MENU = 1,
    SCREEN_LIST = 2,
    SCREEN_ABOUT = 3,
    SCREEN_LANGUAGE = 4,
    SCREEN_SCENARIO = 5
} AppScreen;

static AppScreen current_screen = SCREEN_TITLE;
static CoreInputState menu_input;
static CoreInputState scn_manual_input;
static CoreInputState scn_auto_input;
static CoreScenarioSm scn_sm;

static u8 menu_cursor = 0;
static u8 list_cursor = 0;
static u8 lang_cursor = 0;
static ScenarioSection active_section = SCN_SEC_VIDEO;
static const ScenarioDesc *active_scenario = NULL;
static u8 auto_complete_shown = 0;

static void setup_menu_palettes(void)
{
    PAL_setColor(0, 0x000);
    PAL_setColor(1, 0xEEE);
    PAL_setColor(2, 0x0CE);
    PAL_setColor(16, 0x000);
    PAL_setColor(17, 0x0CE);
}

static void draw_pal_warning_if_needed(u16 row)
{
    if (video_pal != 0u)
    {
        ui_text_draw(BG_A, TXT_PAL_WARNING, 1u, row, PAL0);
    }
}

static void draw_title_screen(void)
{
    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    setup_menu_palettes();

    PAL_setPalette(PAL1, title_img.palette->data, CPU);
    VDP_drawImageEx(BG_B, &title_img,
                    TILE_ATTR_FULL(PAL1, FALSE, FALSE, FALSE, TITLE_IMG_TILE_BASE), 0, 0, FALSE,
                    DMA);

    ui_text_draw(BG_A, TXT_TITLE_HEADING, 12u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_TITLE_PROMPT, 14u, 24u, PAL0);
    draw_pal_warning_if_needed(26u);

    game_state = (u8)CORE_STATE_TITLE;
}

static void draw_menu_cursor(void)
{
    static const TextId menu_items[6] = {
        TXT_MENU_PLAY,   TXT_MENU_VIDEO, TXT_MENU_AUDIO,
        TXT_MENU_SYSTEM, TXT_MENU_ABOUT, TXT_MENU_LANGUAGE,
    };
    u8 i;

    for (i = 0; i < 6u; i++)
    {
        u16 row = (u16)(8u + i * 2u);
        ui_text_draw_ascii(BG_A, (i == menu_cursor) ? ">" : " ", 8u, row, PAL0);
        ui_text_draw(BG_A, menu_items[i], 10u, row, PAL0);
    }
}

static void draw_menu_screen(void)
{
    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    setup_menu_palettes();

    ui_text_draw(BG_A, TXT_MENU_TITLE, 12u, 4u, PAL0);
    draw_menu_cursor();

    ui_text_draw_ascii(BG_A, ROM_VERSION_STR, 2u, 24u, PAL0);
    ui_text_draw_ascii(BG_A, BUILD_ID, 30u, 24u, PAL0);
    draw_pal_warning_if_needed(26u);

    game_state = (u8)CORE_STATE_MENU;
}

static u16 collect_section_scenarios(const ScenarioDesc **out_list, u16 max_items)
{
    u16 total = 0;
    const ScenarioDesc *all = scenario_registry_get(&total);
    u16 found = 0;
    u16 i;

    for (i = 0; i < total && found < max_items; i++)
    {
        if (all[i].section == active_section)
        {
            out_list[found++] = &all[i];
        }
    }

    return found;
}

static void draw_list_screen(void)
{
    const ScenarioDesc *items[16];
    u16 count = collect_section_scenarios(items, 16u);
    u16 i;

    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    setup_menu_palettes();

    for (i = 0; i < count; i++)
    {
        u16 row = (u16)(4u + i);
        ui_text_draw_ascii(BG_A, (i == list_cursor) ? ">" : " ", 2u, row, PAL0);
        ui_text_draw(BG_A, items[i]->name_key, 4u, row, PAL0);
    }

    ui_text_draw(BG_A, TXT_LIST_HELP, 1u, 25u, PAL0);
    game_state = (u8)CORE_STATE_MENU;
}

static void draw_about_screen(void)
{
    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    setup_menu_palettes();

    ui_text_draw(BG_A, TXT_ABOUT_TITLE, 14u, 3u, PAL0);
    ui_text_draw_ascii(BG_A, ROM_VERSION_STR " (" BUILD_ID ")", 11u, 6u, PAL0);
    ui_text_draw(BG_A, TXT_ABOUT_DESC, 2u, 9u, PAL0);
    ui_text_draw(BG_A, TXT_ABOUT_STANDALONE, 2u, 11u, PAL0);
    ui_text_draw(BG_A, TXT_ABOUT_CREDITS, 2u, 14u, PAL0);
    ui_text_draw(BG_A, TXT_ABOUT_LICENSES, 2u, 16u, PAL0);
    ui_text_draw(BG_A, TXT_ABOUT_URL, 2u, 19u, PAL0);

    game_state = (u8)CORE_STATE_MENU;
}

static void draw_language_screen(void)
{
    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    setup_menu_palettes();

    ui_text_draw(BG_A, TXT_LANG_TITLE, 14u, 4u, PAL0);
    ui_text_draw_ascii(BG_A, (lang_cursor == 0u) ? ">" : " ", 10u, 10u, PAL0);
    ui_text_draw(BG_A, TXT_LANG_EN, 12u, 10u, PAL0);
    ui_text_draw_ascii(BG_A, (lang_cursor == 1u) ? ">" : " ", 10u, 12u, PAL0);
    ui_text_draw(BG_A, TXT_LANG_ES, 12u, 12u, PAL0);
    ui_text_draw(BG_A, TXT_LANG_HINT, 10u, 20u, PAL0);

    game_state = (u8)CORE_STATE_MENU;
}

static void open_scenario(const ScenarioDesc *scn, u8 is_auto, u16 current_raw)
{
    active_scenario = scn;
    auto_complete_shown = 0u;

    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    VDP_clearSprites();
    VDP_updateSprites(1, DMA);

    public_ram_reset_scenario(scn->seed);
    core_sm_open(&scn_sm, &scn_manual_input, &scn_auto_input, scn->scenario_id, is_auto != 0u,
                 scn->is_demo != 0u, scn->seed, current_raw);

    game_state = (u8)scn_sm.state;
    scenario_id = scn->scenario_id;
    current_screen = SCREEN_SCENARIO;

    audio_service_stop_all();
    scn->open(scn->seed);
    if (video_pal != 0u && scn->scenario_id != 11u)
    {
        ui_text_draw(BG_A, TXT_PAL_STATUS, 36u, 0u, PAL0);
    }
    platform_resync_vblank();
}

static void close_scenario_to_list(u16 current_raw)
{
    audio_service_stop_all();

    if (active_scenario != NULL && active_scenario->close != NULL)
    {
        active_scenario->close();
    }

    VDP_clearSprites();
    VDP_updateSprites(1, DMA);
    ui_text_clear_plane(BG_A);
    ui_text_clear_plane(BG_B);
    ui_text_clear_plane(WINDOW);
    ui_text_load_font();
    setup_menu_palettes();

    public_ram_reset_scenario(0u);
    active_scenario = NULL;
    auto_complete_shown = 0u;

    core_input_reset(&menu_input, current_raw);
    current_screen = SCREEN_LIST;
    draw_list_screen();
    audio_service_play_bgm(CORE_AUDIO_TRACK_M01, 1u);
    platform_resync_vblank();
}

void app_init(void)
{
    u16 raw = platform_read_pad1();

    ui_text_load_font();
    audio_service_init();
    core_input_reset(&menu_input, raw);
    current_screen = SCREEN_TITLE;
    menu_cursor = 0u;
    draw_title_screen();
    audio_service_play_bgm(CORE_AUDIO_TRACK_M01, 1u);
    audio_service_commit_frame();
}

static void app_step_inner(u16 raw)
{

    if (current_screen == SCREEN_SCENARIO && active_scenario != NULL)
    {
        const CoreInputState *active_in = NULL;
        u16 auto_raw = 0u;
        CoreSmAction act;

        if (scn_sm.is_auto)
        {
            auto_raw = platform_auto_seq_mask(active_scenario->auto_seq,
                                              active_scenario->auto_seq_count, scn_sm.auto_frame);
        }

        act = core_sm_step(&scn_sm, &scn_manual_input, &scn_auto_input, raw, auto_raw, &active_in);

        if (act == CORE_SM_ACTION_EXIT_TO_MENU)
        {
            close_scenario_to_list(raw);
            return;
        }

        if (act == CORE_SM_ACTION_RESTART)
        {
            open_scenario(active_scenario, scn_sm.is_auto ? 1u : 0u, raw);
            return;
        }

        if (active_scenario->is_demo != 0u)
        {
            if (scn_sm.paused)
            {
                audio_service_set_pause_muted(1u);
                audio_service_stop_sfx();
                demo_scene_set_paused_overlay(1u);
            }
            else
            {
                audio_service_set_pause_muted(0u);
                demo_scene_set_paused_overlay(0u);
            }
        }

        if (scn_sm.is_auto && auto_complete_shown != 0u)
        {
            if ((scn_manual_input.pressed & CORE_BTN_A) != 0u)
            {
                open_scenario(active_scenario, 1u, raw);
                return;
            }
        }
        else if (active_scenario->is_demo != 0u && !scn_sm.is_auto &&
                 scn_sm.state == CORE_STATE_DEMO_COMPLETE)
        {
            if ((scn_manual_input.pressed & CORE_BTN_A) != 0u)
            {
                close_scenario_to_list(raw);
                return;
            }
        }
        else if (active_scenario->is_demo != 0u && !scn_sm.is_auto &&
                 scn_sm.state == CORE_STATE_DEMO_DEFEAT)
        {
            if ((scn_manual_input.pressed & CORE_BTN_A) != 0u)
            {
                open_scenario(active_scenario, 0u, raw);
                return;
            }
            if ((scn_manual_input.pressed & CORE_BTN_B) != 0u)
            {
                close_scenario_to_list(raw);
                return;
            }
        }
        else if (!scn_sm.paused)
        {
            active_scenario->step(active_in, game_frames);
            active_scenario->draw();
            if (active_scenario->is_demo != 0u)
            {
                u8 out = demo_scene_get_outcome();
                if (out == 1u)
                {
                    scn_sm.state = CORE_STATE_DEMO_COMPLETE;
                }
                else if (out == 2u)
                {
                    scn_sm.state = CORE_STATE_DEMO_DEFEAT;
                }
            }
            if (active_scenario->scenario_id != 25u || sys05_is_sim_paused() == 0u)
            {
                game_frames = (u32)(game_frames + 1u);
            }

            if (scn_sm.is_auto && game_frames >= active_scenario->auto_duration_frames)
            {
                VDPPlane msg_plane = (active_scenario->is_demo != 0u) ? WINDOW : BG_A;
                u16 row_done = (active_scenario->is_demo != 0u) ? 4u : 12u;
                u16 row_rep = (active_scenario->is_demo != 0u) ? 5u : 14u;
                auto_complete_shown = 1u;
                ui_text_draw(msg_plane, TXT_AUTO_DONE, 10u, row_done, PAL0);
                ui_text_draw(msg_plane, TXT_AUTO_REPEAT, 10u, row_rep, PAL0);
            }
        }

        public_ram_sanitize_rw();
        if (active_scenario->scenario_id != 24u)
        {
            game_state = (u8)scn_sm.state;
        }
        scenario_id = active_scenario->scenario_id;
        return;
    }

    core_input_update(&menu_input, raw);

    if (current_screen == SCREEN_TITLE)
    {
        if ((menu_input.pressed & CORE_BTN_START) != 0u)
        {
            current_screen = SCREEN_MENU;
            draw_menu_screen();
        }
        return;
    }

    if (current_screen == SCREEN_MENU)
    {
        if ((menu_input.pressed & CORE_BTN_UP) != 0u)
        {
            menu_cursor = (menu_cursor == 0u) ? 5u : (u8)(menu_cursor - 1u);
            draw_menu_cursor();
        }
        else if ((menu_input.pressed & CORE_BTN_DOWN) != 0u)
        {
            menu_cursor = (u8)((menu_cursor + 1u) % 6u);
            draw_menu_cursor();
        }
        else if ((menu_input.pressed & CORE_BTN_A) != 0u)
        {
            if (menu_cursor <= 3u)
            {
                active_section = (ScenarioSection)menu_cursor;
                list_cursor = 0u;
                current_screen = SCREEN_LIST;
                draw_list_screen();
            }
            else if (menu_cursor == 4u)
            {
                current_screen = SCREEN_ABOUT;
                draw_about_screen();
            }
            else
            {
                lang_cursor = language;
                current_screen = SCREEN_LANGUAGE;
                draw_language_screen();
            }
        }
        return;
    }

    if (current_screen == SCREEN_LIST)
    {
        const ScenarioDesc *items[16];
        u16 count = collect_section_scenarios(items, 16u);

        if ((menu_input.pressed & CORE_BTN_B) != 0u)
        {
            current_screen = SCREEN_MENU;
            draw_menu_screen();
            return;
        }

        if (count > 0u)
        {
            if ((menu_input.pressed & CORE_BTN_UP) != 0u)
            {
                list_cursor = (list_cursor == 0u) ? (u8)(count - 1u) : (u8)(list_cursor - 1u);
                draw_list_screen();
            }
            else if ((menu_input.pressed & CORE_BTN_DOWN) != 0u)
            {
                list_cursor = (u8)((list_cursor + 1u) % count);
                draw_list_screen();
            }
            else if ((menu_input.pressed & CORE_BTN_A) != 0u)
            {
                const ScenarioDesc *scn = items[list_cursor];
                open_scenario(scn, scn->manual_allowed ? 0u : 1u, raw);
            }
            else if ((menu_input.pressed & CORE_BTN_C) != 0u)
            {
                open_scenario(items[list_cursor], 1u, raw);
            }
        }
        return;
    }

    if (current_screen == SCREEN_ABOUT)
    {
        if ((menu_input.pressed & CORE_BTN_B) != 0u)
        {
            current_screen = SCREEN_MENU;
            draw_menu_screen();
        }
        return;
    }

    if (current_screen == SCREEN_LANGUAGE)
    {
        if ((menu_input.pressed & (CORE_BTN_UP | CORE_BTN_DOWN)) != 0u)
        {
            lang_cursor = (lang_cursor == 0u) ? 1u : 0u;
            draw_language_screen();
        }
        else if ((menu_input.pressed & CORE_BTN_A) != 0u)
        {
            language = lang_cursor;
            draw_language_screen();
        }
        else if ((menu_input.pressed & CORE_BTN_B) != 0u)
        {
            current_screen = SCREEN_MENU;
            draw_menu_screen();
        }
    }
}

void app_step(void)
{
    u16 raw = platform_read_pad1();

    app_step_inner(raw);
    audio_service_commit_frame();
}
