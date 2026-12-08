#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID06_TILE_B (UI_FONT_TILE_BASE + 128u)
#define VID06_TILE_A (VID06_TILE_B + 1u)
#define VID06_TILE_W (VID06_TILE_B + 2u)

static u8 show_a = 1u;
static u8 show_b = 1u;
static u8 show_w = 1u;

static void vid06_apply_planes(void)
{
    VDP_setVerticalScroll(BG_B, show_b ? 0 : 160);
    VDP_setVerticalScroll(BG_A, show_a ? 0 : 160);
    if (show_w != 0u)
    {
        VDP_setWindowVPos(TRUE, 20u);
    }
    else
    {
        VDP_setWindowVPos(FALSE, 0u);
    }
}

static void vid06_open(u32 seed)
{
    u16 x;
    u16 y;

    (void)seed;
    show_a = 1u;
    show_b = 1u;
    show_w = 1u;

    PAL_setPalette(PAL1, title_img.palette->data, CPU);
    VDP_loadTileSet(&ts_vid06_b, VID06_TILE_B, DMA);
    VDP_loadTileSet(&ts_vid06_a, VID06_TILE_A, DMA);
    VDP_loadTileSet(&ts_vid06_w, VID06_TILE_W, DMA);

    for (y = 4u; y < 12u; y++)
    {
        for (x = 2u; x < 38u; x++)
        {
            VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL1, 0, 0, 0, VID06_TILE_B), x, y);
        }
    }
    for (y = 8u; y < 16u; y++)
    {
        for (x = 6u; x < 34u; x++)
        {
            VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, VID06_TILE_A), x, y);
        }
    }
    for (y = 20u; y < 26u; y++)
    {
        for (x = 4u; x < 36u; x++)
        {
            VDP_setTileMapXY(WINDOW, TILE_ATTR_FULL(PAL1, 0, 0, 0, VID06_TILE_W), x, y);
        }
    }

    vid06_apply_planes();
}

static void vid06_step(const CoreInputState *input, u32 game_frame)
{
    u8 dirty = 0u;

    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        show_a ^= 1u;
        dirty = 1u;
    }
    if ((input->pressed & CORE_BTN_B) != 0u)
    {
        show_b ^= 1u;
        dirty = 1u;
    }
    if ((input->pressed & CORE_BTN_C) != 0u)
    {
        show_w ^= 1u;
        dirty = 1u;
    }

    if (dirty != 0u)
    {
        vid06_apply_planes();
    }
}

static void vid06_draw(void) {}

static void vid06_close(void)
{
    VDP_setVerticalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_B, 0);
    VDP_setWindowVPos(FALSE, 0u);
    VDP_clearPlane(WINDOW, TRUE);
    VDP_clearPlane(BG_A, TRUE);
    VDP_clearPlane(BG_B, TRUE);
}

static const AutoSeqSegment vid06_auto_seq[] = {
    {0u, 0u},  {10u, CORE_BTN_A}, {12u, 0u}, {20u, CORE_BTN_B},
    {22u, 0u}, {30u, CORE_BTN_C}, {32u, 0u}, {40u, CORE_BTN_A | CORE_BTN_B | CORE_BTN_C},
    {42u, 0u},
};

const ScenarioDesc scn_vid06 = {
    "VID-06",   6u,          TXT_LIST_VID06, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid06_auto_seq,
    9u,         50u,         vid06_open,     vid06_step,
    vid06_draw, vid06_close,
};
