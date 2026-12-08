#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID03_TILE_BASE (UI_FONT_TILE_BASE + 128u)

static const u16 vid03_palettes[4][16] = {
    {0x000, 0x200, 0x622, 0xA44, 0xEEE},
    {0x000, 0x020, 0x262, 0x4A4, 0xEEE},
    {0x000, 0x002, 0x226, 0x44A, 0xEEE},
    {0x000, 0x022, 0x266, 0x4AA, 0xEEE},
};

static void vid03_open(u32 seed)
{
    u8 i;

    (void)seed;
    ui_text_draw_ascii(BG_A, "VID-03 PALETTES (4 PALS)", 2u, 1u, PAL0);
    VDP_loadTileSet(&ts_vid03, VID03_TILE_BASE, DMA);

    for (i = 0u; i < 4u; i++)
    {
        u16 x = (u16)(56u + i * 64u);
        u8 link = (i < 3u) ? (u8)(i + 1u) : 0u;

        PAL_setPalette((u16)i, vid03_palettes[i], CPU);
        VDP_setSpriteFull(i, (s16)x, 96, SPRITE_SIZE(2, 2),
                          TILE_ATTR_FULL(i, 0, 0, 0, VID03_TILE_BASE), link);
    }
    /* Keep white font color visible on PAL0 index 1 */
    PAL_setColor(1, 0xEEE);
    VDP_updateSprites(4u, DMA);
}

static void vid03_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    (void)game_frame;
}

static void vid03_draw(void) {}

static void vid03_close(void)
{
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment vid03_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_vid03 = {
    "VID-03",   3u,          TXT_LIST_VID03, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid03_auto_seq,
    1u,         2u,          vid03_open,     vid03_step,
    vid03_draw, vid03_close,
};
