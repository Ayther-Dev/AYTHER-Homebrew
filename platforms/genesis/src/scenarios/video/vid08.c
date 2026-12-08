#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"

static Sprite *anim_sprites[3] = {NULL, NULL, NULL};

static void vid08_open(u32 seed)
{
    static const s16 xs[3] = {56, 144, 232};
    u8 i;

    (void)seed;
    ui_text_draw_ascii(BG_A, "VID-08 ANIMATION (1 / 4 / 8)", 2u, 1u, PAL0);

    SPR_init();
    PAL_setPalette(PAL1, spr_hero.palette->data, CPU);

    for (i = 0u; i < 3u; i++)
    {
        anim_sprites[i] = SPR_addSprite(&spr_hero, xs[i], 96, TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
        SPR_setAnim(anim_sprites[i], 0u);
        SPR_setFrame(anim_sprites[i], 0u);
    }
    SPR_update();
}

static void vid08_step(const CoreInputState *input, u32 game_frame)
{
    static const u8 cadences[3] = {1u, 4u, 8u};
    u8 i;

    (void)input;
    for (i = 0u; i < 3u; i++)
    {
        if (anim_sprites[i] != NULL)
        {
            u16 step = (u16)((game_frame / cadences[i]) % 4u);
            SPR_setFrame(anim_sprites[i], (s16)step);
        }
    }
}

static void vid08_draw(void)
{
    SPR_update();
}

static void vid08_close(void)
{
    u8 i;

    for (i = 0u; i < 3u; i++)
    {
        if (anim_sprites[i] != NULL)
        {
            SPR_releaseSprite(anim_sprites[i]);
            anim_sprites[i] = NULL;
        }
    }
    SPR_end();
}

static const AutoSeqSegment vid08_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_vid08 = {
    "VID-08",   8u,          TXT_LIST_VID08, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid08_auto_seq,
    1u,         30u,         vid08_open,     vid08_step,
    vid08_draw, vid08_close,
};
