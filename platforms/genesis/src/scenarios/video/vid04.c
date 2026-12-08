#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

#define VID04_TILE_BASE (UI_FONT_TILE_BASE + 128u)

static void vid04_open(u32 seed)
{
    static const u16 xs[4] = {64u, 128u, 192u, 256u};
    static const u8 hflips[4] = {0u, 1u, 0u, 1u};
    static const u8 vflips[4] = {0u, 0u, 1u, 1u};
    u8 i;

    (void)seed;
    ui_text_draw_ascii(BG_A, "VID-04 FLIPS (N / H / V / HV)", 2u, 1u, PAL0);
    PAL_setPalette(PAL1, title_img.palette->data, CPU);
    VDP_loadTileSet(&ts_vid04, VID04_TILE_BASE, DMA);

    for (i = 0u; i < 4u; i++)
    {
        u8 link = (i < 3u) ? (u8)(i + 1u) : 0u;
        VDP_setSpriteFull(i, (s16)xs[i], 96, SPRITE_SIZE(2, 2),
                          TILE_ATTR_FULL(PAL1, 0, vflips[i], hflips[i], VID04_TILE_BASE), link);
    }

    VDP_updateSprites(4u, DMA);
}

static void vid04_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    (void)game_frame;
}

static void vid04_draw(void) {}

static void vid04_close(void)
{
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment vid04_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_vid04 = {
    "VID-04",   4u,          TXT_LIST_VID04, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid04_auto_seq,
    1u,         2u,          vid04_open,     vid04_step,
    vid04_draw, vid04_close,
};
