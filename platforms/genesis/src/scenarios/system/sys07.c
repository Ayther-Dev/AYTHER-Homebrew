#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"
#include "resources.h"

static Sprite *sys07_sprite = NULL;
static u32 sys07_counter = 0u;
static u8 sys07_note_turn = 0u;

static void fmt_u32_5(char *buf, u32 v)
{
    for (u8 i = 0u; i < 5u; i++)
    {
        buf[4u - i] = (char)('0' + (v % 10u));
        v /= 10u;
    }
    buf[5] = '\0';
}

static void sys07_open(u32 seed)
{
    (void)seed;
    sys07_counter = 0u;
    sys07_note_turn = 0u;
    player_x = 32;
    player_y = 112;

    SPR_init();
    PAL_setPalette(PAL1, spr_hero.palette->data, CPU);
    sys07_sprite = SPR_addSprite(&spr_hero, player_x, player_y, TILE_ATTR(PAL1, 0, 0, 0));
    SPR_update();

    ui_text_draw_ascii(BG_A, "SYS-07 SAVE STATE TEST", 2u, 2u, PAL0);
    ui_text_draw_ascii(BG_A, "COUNTER:", 2u, 5u, PAL0);
}

static void sys07_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    sys07_counter = (u32)(sys07_counter + 1u);
    player_x = (s16)(32 + ((game_frame * 4u) % 240u));

    if ((game_frame % 8u) == 0u)
    {
        audio_service_play_sfx(sys07_note_turn == 0u ? AUDIO_SFX_02 : AUDIO_SFX_03);
        sys07_note_turn = (sys07_note_turn == 0u) ? 1u : 0u;
    }

    if (sys07_sprite != NULL)
    {
        SPR_setPosition(sys07_sprite, player_x, player_y);
        SPR_update();
    }
}

static void sys07_draw(void)
{
    char buf[6];
    fmt_u32_5(buf, sys07_counter);
    ui_text_draw_ascii(BG_A, buf, 11u, 5u, PAL0);
    ui_text_draw_ascii(BG_A, sys07_note_turn == 0u ? "NOTE: A" : "NOTE: B", 2u, 7u, PAL0);
}

static void sys07_close(void)
{
    audio_service_stop_all();
    SPR_end();
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment sys07_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_sys07 = {
    "SYS-07",
    27u,
    TXT_LIST_SYS07,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys07_auto_seq,
    (u16)(sizeof(sys07_auto_seq) / sizeof(sys07_auto_seq[0])),
    30u,
    sys07_open,
    sys07_step,
    sys07_draw,
    sys07_close,
};
