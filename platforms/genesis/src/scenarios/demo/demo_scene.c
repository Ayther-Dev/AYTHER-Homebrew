#include "../scenario.h"

#include <genesis.h>

#include "../../app/hud.h"
#include "../../app/text_table.h"
#include "../../core/demo_rules.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"
#include "resources.h"

#define DEMO_TILE_BASE_FAR (UI_FONT_TILE_BASE + 144u)
#define DEMO_TILE_BASE_NEAR (DEMO_TILE_BASE_FAR + 64u)

static CoreDemoState demo_state;
static Sprite *hero_sprite = NULL;
static Sprite *item_sprite = NULL;
static Sprite *enemy_sprites[DEMO_TOTAL_ENEMIES];
static s16 last_near_col = -1;
static s16 last_far_col = -1;
static u8 demo_pause_drawn = 0u;
static u8 demo_end_drawn = 0u;

u8 demo_scene_get_outcome(void)
{
    return (u8)demo_state.outcome;
}

void demo_scene_set_paused_overlay(u8 paused)
{
    if (paused != 0u && demo_pause_drawn == 0u)
    {
        ui_text_draw(WINDOW, TXT_DEMO_PAUSED, 16u, 1u, PAL0);
        ui_text_draw(WINDOW, TXT_DEMO_PAUSE_HINT, 8u, 3u, PAL0);
        demo_pause_drawn = 1u;
    }
    else if (paused == 0u && demo_pause_drawn != 0u)
    {
        ui_text_draw_ascii(WINDOW, "                              ", 4u, 1u, PAL0);
        ui_text_draw_ascii(WINDOW, "                              ", 4u, 3u, PAL0);
        hud_init_on((u16)WINDOW, demo_state.score, demo_state.player_hp, demo_state.moves_done);
        demo_pause_drawn = 0u;
    }
}

static void draw_single_col(VDPPlane plane, const TileMap *tm, u16 tile_base, s16 map_col)
{
    if (map_col < 0 || map_col >= 160)
    {
        return;
    }
    u16 dst_x = (u16)((u16)map_col & 63u);
    VDP_setTileMapEx(plane, tm, TILE_ATTR_FULL(PAL1, 0, 0, 0, tile_base), dst_x, 0u, (u16)map_col,
                     0u, 1u, 28u, CPU);
}

static void sync_plane_columns(s16 cam_x)
{
    s16 near_col = (s16)(cam_x >> 3);
    s16 far_col = (s16)((cam_x >> 1) >> 3);

    if (last_near_col < 0)
    {
        for (s16 c = near_col; c < near_col + 42; c++)
        {
            draw_single_col(BG_A, img_level_near.tilemap, DEMO_TILE_BASE_NEAR, c);
        }
        last_near_col = near_col;
    }
    else
    {
        while (last_near_col < near_col)
        {
            last_near_col++;
            draw_single_col(BG_A, img_level_near.tilemap, DEMO_TILE_BASE_NEAR,
                            (s16)(last_near_col + 41));
        }
        while (last_near_col > near_col)
        {
            last_near_col--;
            draw_single_col(BG_A, img_level_near.tilemap, DEMO_TILE_BASE_NEAR, last_near_col);
        }
    }

    if (last_far_col < 0)
    {
        for (s16 c = far_col; c < far_col + 42; c++)
        {
            draw_single_col(BG_B, img_level_far.tilemap, DEMO_TILE_BASE_FAR, c);
        }
        last_far_col = far_col;
    }
    else
    {
        while (last_far_col < far_col)
        {
            last_far_col++;
            draw_single_col(BG_B, img_level_far.tilemap, DEMO_TILE_BASE_FAR,
                            (s16)(last_far_col + 41));
        }
        while (last_far_col > far_col)
        {
            last_far_col--;
            draw_single_col(BG_B, img_level_far.tilemap, DEMO_TILE_BASE_FAR, last_far_col);
        }
    }
}

static void sync_public_ram_from_demo(void)
{
    player_x = demo_state.player_x;
    player_y = demo_state.player_y;
    player_health = demo_state.player_hp;
    player_action = (u8)demo_state.player_action;
    player_direction = demo_state.player_dir;
    animation_frame = demo_state.anim_frame;
    enemy_count = demo_state.active_enemy_count;
    score = demo_state.score;
    moves_done = demo_state.moves_done;
}

static void sync_sprites_from_demo(void)
{
    s16 cam_x = demo_state.camera_x;

    VDP_setHorizontalScroll(BG_A, (s16)(-cam_x));
    VDP_setHorizontalScroll(BG_B, (s16)(-(cam_x >> 1)));
    sync_plane_columns(cam_x);

    if (hero_sprite != NULL)
    {
        SPR_setPosition(hero_sprite, (s16)(demo_state.player_x - cam_x), demo_state.player_y);
        SPR_setHFlip(hero_sprite, demo_state.player_dir != 0u);
        SPR_setFrame(hero_sprite, (s16)demo_state.anim_frame);
    }

    if (item_sprite != NULL)
    {
        if (demo_state.item_active)
        {
            s16 ix = (s16)(demo_state.item_x - cam_x);
            if (ix >= -16 && ix <= 320)
            {
                SPR_setVisibility(item_sprite, VISIBLE);
                SPR_setPosition(item_sprite, ix, demo_state.item_y);
            }
            else
            {
                SPR_setVisibility(item_sprite, HIDDEN);
            }
        }
        else
        {
            SPR_setVisibility(item_sprite, HIDDEN);
        }
    }

    for (u8 i = 0u; i < DEMO_TOTAL_ENEMIES; i++)
    {
        if (enemy_sprites[i] == NULL)
        {
            continue;
        }
        if (demo_state.enemies[i].active)
        {
            s16 ex = (s16)(demo_state.enemies[i].x - cam_x);
            if (ex >= -32 && ex <= 320)
            {
                u8 pose = 0u;
                if (demo_state.enemies[i].hit_timer > 0u)
                {
                    pose = 4u;
                }
                else if (demo_state.enemies[i].attack_timer > 0u)
                {
                    pose = (demo_state.enemies[i].attack_timer > 7u) ? 2u : 3u;
                }
                else
                {
                    pose = (u8)((demo_state.enemies[i].anim_tick >> 3u) & 1u);
                }
                SPR_setVisibility(enemy_sprites[i], VISIBLE);
                SPR_setPosition(enemy_sprites[i], ex, demo_state.enemies[i].y);
                SPR_setHFlip(enemy_sprites[i], demo_state.enemies[i].dir != 0u);
                SPR_setFrame(enemy_sprites[i], (s16)pose);
            }
            else
            {
                SPR_setVisibility(enemy_sprites[i], HIDDEN);
            }
        }
        else
        {
            SPR_setVisibility(enemy_sprites[i], HIDDEN);
        }
    }

    SPR_update();
}

static void demo_open(u32 seed)
{
    (void)seed;
    core_demo_init(&demo_state);
    last_near_col = -1;
    last_far_col = -1;
    demo_pause_drawn = 0u;
    demo_end_drawn = 0u;

    VDP_setPlaneSize(64u, 32u, TRUE);
    VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_PLANE);
    VDP_setWindowVPos(FALSE, 6u);

    PAL_setPalette(PAL1, spr_hero.palette->data, CPU);
    VDP_loadTileSet(img_level_far.tileset, DEMO_TILE_BASE_FAR, DMA);
    VDP_loadTileSet(img_level_near.tileset, DEMO_TILE_BASE_NEAR, DMA);

    SPR_init();
    hero_sprite = SPR_addSprite(&spr_hero, demo_state.player_x, demo_state.player_y,
                                TILE_ATTR(PAL1, 0, 0, 0));
    item_sprite =
        SPR_addSprite(&spr_item, demo_state.item_x, demo_state.item_y, TILE_ATTR(PAL1, 0, 0, 0));
    for (u8 i = 0u; i < DEMO_TOTAL_ENEMIES; i++)
    {
        enemy_sprites[i] = SPR_addSprite(&spr_enemy, demo_state.enemies[i].x,
                                         demo_state.enemies[i].y, TILE_ATTR(PAL1, 0, 0, 0));
        if (enemy_sprites[i] != NULL)
        {
            SPR_setVisibility(enemy_sprites[i], HIDDEN);
        }
    }

    hud_init_on((u16)WINDOW, demo_state.score, demo_state.player_hp, demo_state.moves_done);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M02, 1u);

    sync_public_ram_from_demo();
    sync_sprites_from_demo();
}

static void demo_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    DemoOutcome prev_outcome = demo_state.outcome;
    DemoOutcome outcome = core_demo_step(&demo_state, input);

    if (demo_state.ev_player_attack)
    {
        audio_service_play_sfx(AUDIO_SFX_01);
    }
    if (demo_state.ev_enemy_hit)
    {
        audio_service_play_sfx(AUDIO_SFX_03);
    }
    if (demo_state.ev_player_hit)
    {
        audio_service_play_sfx(AUDIO_SFX_04);
    }
    if (demo_state.ev_item_collected)
    {
        audio_service_play_sfx(AUDIO_SFX_05);
    }

    if (prev_outcome == DEMO_OUTCOME_ONGOING && outcome == DEMO_OUTCOME_COMPLETE)
    {
        audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    }
    else if (prev_outcome == DEMO_OUTCOME_ONGOING && outcome == DEMO_OUTCOME_DEFEAT)
    {
        audio_service_stop_bgm();
        audio_service_play_sfx(AUDIO_SFX_04);
    }

    sync_public_ram_from_demo();
}

static void clear_hud_rows(void)
{
    ui_text_draw_ascii(WINDOW, "                            ", 2u, 2u, PAL0);
    ui_text_draw_ascii(WINDOW, "                            ", 2u, 4u, PAL0);
}

static void demo_draw(void)
{
    hud_update_score(demo_state.score);
    hud_update_health(demo_state.player_hp);
    hud_update_moves(demo_state.moves_done);
    sync_sprites_from_demo();

    if (demo_end_drawn == 0u)
    {
        if (demo_state.outcome == DEMO_OUTCOME_COMPLETE)
        {
            clear_hud_rows();
            ui_text_draw(WINDOW, TXT_DEMO_COMPLETE, 11u, 1u, PAL0);
            ui_text_draw(WINDOW, TXT_DEMO_COMPLETE_HINT, 11u, 2u, PAL0);
            demo_end_drawn = 1u;
        }
        else if (demo_state.outcome == DEMO_OUTCOME_DEFEAT)
        {
            clear_hud_rows();
            ui_text_draw(WINDOW, TXT_DEMO_DEFEAT, 15u, 1u, PAL0);
            ui_text_draw(WINDOW, TXT_DEMO_DEFEAT_HINT, 11u, 2u, PAL0);
            demo_end_drawn = 1u;
        }
    }
}

static void demo_close(void)
{
    audio_service_stop_all();
    SPR_end();
    hero_sprite = NULL;
    item_sprite = NULL;
    for (u8 i = 0u; i < DEMO_TOTAL_ENEMIES; i++)
    {
        enemy_sprites[i] = NULL;
    }
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
    VDP_setHorizontalScroll(BG_A, 0);
    VDP_setHorizontalScroll(BG_B, 0);
    VDP_setWindowVPos(FALSE, 0u);
    ui_text_clear_plane(WINDOW);
}

/*
 * DEMO-01 auto sequence (1850 frames, within 1800..3600):
 * - Segment 1 (0..260): idle (0..60), walk (60..90), short run 24px (120..128), jump (160)
 * - Segment 2 (260..600): walk to enemy 1 (x=120 triggers spawn at 380), take hit, defeat enemy 1
 * - Segment 3 (600..1850): advance & defeat enemies 2 & 3, pick up item at x=1080, finish run 32px
 * -> DEMO_COMPLETE
 */
static const AutoSeqSegment demo01_auto_seq[] = {
    {0u, 0u},    {60u, CORE_BTN_RIGHT},  {90u, 0u},  {120u, CORE_BTN_RIGHT | CORE_BTN_C},
    {128u, 0u},  {160u, CORE_BTN_B},     {164u, 0u}, {260u, CORE_BTN_RIGHT},
    {290u, 0u},  {335u, CORE_BTN_A},     {339u, 0u}, {355u, CORE_BTN_A},
    {359u, 0u},  {380u, CORE_BTN_RIGHT}, {570u, 0u}, {580u, CORE_BTN_A},
    {584u, 0u},  {600u, CORE_BTN_A},     {604u, 0u}, {620u, CORE_BTN_RIGHT},
    {760u, 0u},  {770u, CORE_BTN_A},     {774u, 0u}, {790u, CORE_BTN_A},
    {794u, 0u},  {820u, CORE_BTN_RIGHT}, {940u, 0u}, {1820u, CORE_BTN_RIGHT | CORE_BTN_C},
    {1835u, 0u},
};

/*
 * DEMO-02 auto sequence (defeat):
 * Walk right to trigger enemy 1 and stand still until 8 hits reduce HP to 0 -> DEMO_DEFEAT.
 */
static const AutoSeqSegment demo02_auto_seq[] = {
    {0u, CORE_BTN_RIGHT},
    {110u, 0u},
};

const ScenarioDesc scn_demo01 = {
    "DEMO-01",
    29u,
    TXT_LIST_DEMO01,
    SCN_SEC_DEMO,
    1u,
    1u,
    0x00C0FFEEu,
    demo01_auto_seq,
    (u16)(sizeof(demo01_auto_seq) / sizeof(demo01_auto_seq[0])),
    1900u,
    demo_open,
    demo_step,
    demo_draw,
    demo_close,
};

const ScenarioDesc scn_demo02 = {
    "DEMO-02",
    30u,
    TXT_LIST_DEMO02,
    SCN_SEC_DEMO,
    0u,
    1u,
    0x00C0FFEEu,
    demo02_auto_seq,
    (u16)(sizeof(demo02_auto_seq) / sizeof(demo02_auto_seq[0])),
    450u,
    demo_open,
    demo_step,
    demo_draw,
    demo_close,
};
