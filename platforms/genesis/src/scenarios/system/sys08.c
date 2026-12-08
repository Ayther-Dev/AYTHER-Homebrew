#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/input.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"
#include "resources.h"

static Sprite *sys08_sprite = NULL;

static void update_context_vars(void)
{
    enemy_count = (sprite_context == 0u) ? 1u : 0u;
}

static void sys08_open(u32 seed)
{
    (void)seed;
    sprite_context = 0u;
    update_context_vars();

    SPR_init();
    PAL_setPalette(PAL1, spr_enemy.palette->data, CPU);
    sys08_sprite = SPR_addSprite(&spr_enemy, 144, 104, TILE_ATTR(PAL1, 0, 0, 0));
    SPR_update();

    ui_text_draw_ascii(BG_A, "SYS-08 CONTEXT TEST", 2u, 2u, PAL0);
    ui_text_draw_ascii(BG_A, "A:TOGGLE CONTEXT", 2u, 4u, PAL0);
}

static void sys08_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        sprite_context = (sprite_context == 0u) ? 1u : 0u;
        update_context_vars();
    }
    SPR_update();
}

static void sys08_draw(void)
{
    char buf[2] = {(char)('0' + enemy_count), '\0'};
    ui_text_draw(BG_A, sprite_context == 0u ? TXT_SYS_CTX_ENEMY : TXT_SYS_CTX_DECOR, 2u, 6u, PAL0);
    ui_text_draw_ascii(BG_A, "ENEMY_COUNT:", 2u, 8u, PAL0);
    ui_text_draw_ascii(BG_A, buf, 15u, 8u, PAL0);
}

static void sys08_close(void)
{
    SPR_end();
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment sys08_auto_seq[] = {
    {0u, 0u},
    {10u, CORE_BTN_A},
    {13u, 0u},
};

const ScenarioDesc scn_sys08 = {
    "SYS-08",
    28u,
    TXT_LIST_SYS08,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys08_auto_seq,
    (u16)(sizeof(sys08_auto_seq) / sizeof(sys08_auto_seq[0])),
    20u,
    sys08_open,
    sys08_step,
    sys08_draw,
    sys08_close,
};
