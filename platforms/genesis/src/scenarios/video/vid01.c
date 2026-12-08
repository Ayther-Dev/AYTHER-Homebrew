#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID01_TILE_BASE (UI_FONT_TILE_BASE + 128u)

static const TileSet *const vid01_tilesets[16] = {
    &ts_vid01_1x1, &ts_vid01_1x2, &ts_vid01_1x3, &ts_vid01_1x4, &ts_vid01_2x1, &ts_vid01_2x2,
    &ts_vid01_2x3, &ts_vid01_2x4, &ts_vid01_3x1, &ts_vid01_3x2, &ts_vid01_3x3, &ts_vid01_3x4,
    &ts_vid01_4x1, &ts_vid01_4x2, &ts_vid01_4x3, &ts_vid01_4x4,
};

static void vid01_open(u32 seed)
{
    u16 tile_cursor = VID01_TILE_BASE;
    u16 idx = 0;
    u8 w;
    u8 h;

    (void)seed;
    ui_text_draw_ascii(BG_A, "VID-01 SPRITES 16 SIZES", 2u, 1u, PAL0);
    PAL_setPalette(PAL1, ts_vid01_1x1.tiles ? (u16 *)title_img.palette->data : NULL, CPU);

    for (w = 1u; w <= 4u; w++)
    {
        for (h = 1u; h <= 4u; h++)
        {
            const TileSet *ts = vid01_tilesets[idx];
            u16 x = (u16)(32u + (h - 1u) * 72u);
            u16 y = (u16)(36u + (w - 1u) * 44u);
            u8 link = (idx < 15u) ? (u8)(idx + 1u) : 0u;

            VDP_loadTileSet(ts, tile_cursor, DMA);
            VDP_setSpriteFull((u8)idx, (s16)x, (s16)y, SPRITE_SIZE(w, h),
                              TILE_ATTR_FULL(PAL1, 0, 0, 0, tile_cursor), link);
            tile_cursor = (u16)(tile_cursor + ts->numTile);
            idx++;
        }
    }

    VDP_updateSprites(16u, DMA);
}

static void vid01_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    (void)game_frame;
}

static void vid01_draw(void) {}

static void vid01_close(void)
{
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment vid01_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_vid01 = {
    "VID-01",   1u,          TXT_LIST_VID01, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid01_auto_seq,
    1u,         2u,          vid01_open,     vid01_step,
    vid01_draw, vid01_close,
};
