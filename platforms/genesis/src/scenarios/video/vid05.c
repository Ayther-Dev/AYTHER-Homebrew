#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID05_TILE_BASE (UI_FONT_TILE_BASE + 128u)
#define VID05_ANIM_SLOT (VID05_TILE_BASE + 5u)

static u8 last_anim_step = 0xFFu;

static void vid05_open(u32 seed)
{
    u16 x;
    u16 y;

    (void)seed;
    last_anim_step = 0xFFu;
    ui_text_draw_ascii(BG_A, "VID-05 TILES (IND / REP / ANIM)", 2u, 1u, PAL0);
    PAL_setPalette(PAL1, title_img.palette->data, CPU);

    /* Load tiles 0..5 (4 individual + 1 repeated + 1 initial anim frame) */
    VDP_loadTileData(ts_vid05.tiles, VID05_TILE_BASE, 6u, DMA);

    /* 4 individual tiles */
    for (x = 0u; x < 4u; x++)
    {
        VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, (u16)(VID05_TILE_BASE + x)),
                         (u16)(4u + x * 2u), 8u);
    }

    /* Repeated tile 4 drawn 4x4 times, stored only once in VRAM */
    for (y = 0u; y < 4u; y++)
    {
        for (x = 0u; x < 4u; x++)
        {
            VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, (u16)(VID05_TILE_BASE + 4u)),
                             (u16)(16u + x), (u16)(7u + y));
        }
    }

    /* Animated tile slot */
    VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, 0, 0, 0, VID05_ANIM_SLOT), 28u, 8u);
}

static void vid05_step(const CoreInputState *input, u32 game_frame)
{
    u8 step = (u8)((game_frame / 15u) % 4u);

    (void)input;
    if (step != last_anim_step)
    {
        last_anim_step = step;
        VDP_loadTileData(ts_vid05.tiles + ((5u + step) * 8u), VID05_ANIM_SLOT, 1u, DMA);
    }
}

static void vid05_draw(void) {}

static void vid05_close(void)
{
    ui_text_clear_plane(BG_A);
}

static const AutoSeqSegment vid05_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_vid05 = {
    "VID-05",   5u,          TXT_LIST_VID05, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid05_auto_seq,
    1u,         60u,         vid05_open,     vid05_step,
    vid05_draw, vid05_close,
};
