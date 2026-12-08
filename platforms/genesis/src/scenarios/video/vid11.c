#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

static void vid11_open(u32 seed)
{
    (void)seed;
    ui_text_clear_plane(BG_A);
    PAL_setPalette(PAL1, title_img.palette->data, CPU);
    VDP_drawImageEx(BG_B, &title_img, TILE_ATTR_FULL(PAL1, FALSE, FALSE, FALSE, TILE_USER_INDEX), 0,
                    0, FALSE, DMA);
}

static void vid11_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    (void)game_frame;
}

static void vid11_draw(void) {}

static void vid11_close(void)
{
    ui_text_clear_plane(BG_B);
}

static const AutoSeqSegment vid11_auto_seq[] = {
    {0u, 0u},
};

static const ScenarioDesc scenarios[] = {
    {
        "VID-11",
        11u,
        TXT_LIST_VID11,
        SCN_SEC_VIDEO,
        1u,
        0u,
        0x00C0FFEEu,
        vid11_auto_seq,
        1u,
        1u,
        vid11_open,
        vid11_step,
        vid11_draw,
        vid11_close,
    },
};

const ScenarioDesc *scenario_registry_get(u16 *count)
{
    *count = (u16)(sizeof(scenarios) / sizeof(scenarios[0]));
    return scenarios;
}
