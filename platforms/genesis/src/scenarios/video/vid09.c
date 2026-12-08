#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID09_TILE_BASE (UI_FONT_TILE_BASE + 128u)

static void vid09_open(u32 seed)
{
    u8 i;
    u16 tile_a = VID09_TILE_BASE;
    u16 tile_b = (u16)(VID09_TILE_BASE + 1u);
    u16 tile_s = (u16)(VID09_TILE_BASE + 2u);

    (void)seed;
    ui_text_draw_ascii(BG_A, "VID-09 PRIORITY (8 COMBOS)", 2u, 1u, PAL0);

    PAL_setPalette(PAL1, title_img.palette->data, CPU);
    VDP_loadTileSet(&ts_vid06_a, tile_a, DMA);
    VDP_loadTileSet(&ts_vid06_b, tile_b, DMA);
    VDP_loadTileSet(&ts_vid04, tile_s, DMA);

    for (i = 0u; i < 8u; i++)
    {
        u8 sp_p = (u8)((i >> 2) & 1u);
        u8 a_p = (u8)((i >> 1) & 1u);
        u8 b_p = (u8)(i & 1u);
        u16 col = (u16)(2u + (i % 4u) * 9u);
        u16 row = (u16)(5u + (i / 4u) * 10u);
        char lbl[4];

        lbl[0] = (char)('0' + sp_p);
        lbl[1] = (char)('0' + a_p);
        lbl[2] = (char)('0' + b_p);
        lbl[3] = '\0';

        ui_text_draw_ascii(BG_A, lbl, col, (u16)(row - 1u), PAL0);
        VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL1, b_p, 0, 0, tile_b), col, row);
        VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL1, b_p, 0, 0, tile_b), (u16)(col + 1u), row);
        VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, a_p, 0, 0, tile_a), (u16)(col + 1u), row);
        VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, a_p, 0, 0, tile_a), (u16)(col + 2u), row);

        VDP_setSpriteFull(i, (s16)(col * 8u + 4u), (s16)(row * 8u), SPRITE_SIZE(2, 2),
                          TILE_ATTR_FULL(PAL1, sp_p, 0, 0, tile_s), (u8)(i + 1u));
    }

    /* Two overlapping sprites to demonstrate SAT draw order (entry 8 over entry 9) */
    VDP_setSpriteFull(8u, 144, 184, SPRITE_SIZE(2, 2), TILE_ATTR_FULL(PAL1, 1, 0, 0, tile_s), 9u);
    VDP_setSpriteFull(9u, 152, 188, SPRITE_SIZE(2, 2), TILE_ATTR_FULL(PAL1, 1, 1, 1, tile_s), 0u);
    VDP_updateSprites(10u, DMA);
}

static void vid09_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    (void)game_frame;
}

static void vid09_draw(void) {}

static void vid09_close(void)
{
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment vid09_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_vid09 = {
    "VID-09",   9u,          TXT_LIST_VID09, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid09_auto_seq,
    1u,         2u,          vid09_open,     vid09_step,
    vid09_draw, vid09_close,
};
