#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID07_TILE_BASE (UI_FONT_TILE_BASE + 128u)

static u8 scroll_mode = 0u;
static s16 scroll_pos = 0;
static s16 hscroll_strips[28];
static s16 hscroll_lines[224];
static s16 vscroll_cols[20];

static void vid07_apply_scroll_mode(u8 mode)
{
    scroll_mode = (u8)(mode % 5u);
    VDP_setHorizontalScroll(BG_A, 0);
    VDP_setHorizontalScroll(BG_B, 0);
    VDP_setVerticalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_B, 0);

    if (scroll_mode == 0u)
    {
        VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_PLANE);
    }
    else if (scroll_mode == 1u)
    {
        VDP_setScrollingMode(HSCROLL_TILE, VSCROLL_PLANE);
    }
    else if (scroll_mode == 2u)
    {
        VDP_setScrollingMode(HSCROLL_LINE, VSCROLL_PLANE);
    }
    else if (scroll_mode == 3u)
    {
        VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_PLANE);
    }
    else
    {
        VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_COLUMN);
    }
}

static void vid07_open(u32 seed)
{
    u16 x;
    u16 y;
    u16 grid_base;

    (void)seed;
    scroll_pos = 0;

    PAL_setPalette(PAL1, img_vid07_parallax.palette->data, CPU);
    VDP_drawImageEx(BG_B, &img_vid07_parallax,
                    TILE_ATTR_FULL(PAL1, FALSE, FALSE, FALSE, VID07_TILE_BASE), 0, 0, FALSE, DMA);

    grid_base = (u16)(VID07_TILE_BASE + img_vid07_parallax.tileset->numTile);
    VDP_loadTileSet(&ts_vid07_grid, grid_base, DMA);
    for (y = 0u; y < 32u; y += 2u)
    {
        for (x = 0u; x < 64u; x += 2u)
        {
            VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, grid_base), x, y);
            VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, (u16)(grid_base + 1u)), x + 1u, y);
            VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, (u16)(grid_base + 2u)), x, y + 1u);
            VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, (u16)(grid_base + 3u)), x + 1u,
                             y + 1u);
        }
    }

    vid07_apply_scroll_mode(0u);
}

static void vid07_step(const CoreInputState *input, u32 game_frame)
{
    u16 i;

    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        vid07_apply_scroll_mode((u8)(scroll_mode + 1u));
        scroll_pos = 0;
    }

    scroll_pos = (s16)(scroll_pos + 2);

    if (scroll_mode == 1u)
    {
        for (i = 0u; i < 28u; i++)
        {
            u16 speed = (i < 9u) ? 1u : ((i < 18u) ? 2u : 3u);
            hscroll_strips[i] = (s16)(-(scroll_pos * (s16)speed) / 2);
        }
    }
    else if (scroll_mode == 2u)
    {
        for (i = 0u; i < 224u; i++)
        {
            hscroll_lines[i] = (s16)(-(scroll_pos + (s16)(i & 7u)));
        }
    }
    else if (scroll_mode == 4u)
    {
        for (i = 0u; i < 20u; i++)
        {
            vscroll_cols[i] = (s16)(scroll_pos + (s16)((i & 3u) * 8u));
        }
    }
}

static void vid07_draw(void)
{
    if (scroll_mode == 0u)
    {
        VDP_setHorizontalScroll(BG_B, (s16)(-scroll_pos));
        VDP_setHorizontalScroll(BG_A, (s16)(-(scroll_pos * 2)));
    }
    else if (scroll_mode == 1u)
    {
        VDP_setHorizontalScrollTile(BG_B, 0u, hscroll_strips, 28u, DMA);
    }
    else if (scroll_mode == 2u)
    {
        VDP_setHorizontalScrollLine(BG_B, 0u, hscroll_lines, 224u, DMA);
    }
    else if (scroll_mode == 3u)
    {
        VDP_setVerticalScroll(BG_A, scroll_pos);
        VDP_setVerticalScroll(BG_B, (s16)(scroll_pos / 2));
    }
    else
    {
        VDP_setVerticalScrollTile(BG_A, 0u, vscroll_cols, 20u, DMA);
    }
}

static void vid07_close(void)
{
    VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_PLANE);
    VDP_setHorizontalScroll(BG_A, 0);
    VDP_setHorizontalScroll(BG_B, 0);
    VDP_setVerticalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_B, 0);
}

static const AutoSeqSegment vid07_auto_seq[] = {
    {0u, 0u},          {15u, CORE_BTN_A}, {17u, 0u},         {30u, CORE_BTN_A}, {32u, 0u},
    {45u, CORE_BTN_A}, {47u, 0u},         {60u, CORE_BTN_A}, {62u, 0u},         {120u, 0u},
};

const ScenarioDesc scn_vid07 = {
    "VID-07",       7u,  TXT_LIST_VID07, SCN_SEC_VIDEO, 1u,         0u,         0x00C0FFEEu,
    vid07_auto_seq, 10u, 200u,           vid07_open,    vid07_step, vid07_draw, vid07_close,
};
