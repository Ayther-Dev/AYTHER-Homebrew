#include "../scenario.h"

#include <genesis.h>
#include "resources.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"

static Sprite *hero_sprite = NULL;

static void vid02_open(u32 seed)
{
    (void)seed;
    ui_text_draw_ascii(BG_A, "VID-02 METASPRITES", 2u, 1u, PAL0);

    SPR_init();
    PAL_setPalette(PAL1, spr_hero.palette->data, CPU);

    player_x = 144;
    player_y = 96;
    player_direction = 0u;
    animation_frame = 0u;

    hero_sprite =
        SPR_addSprite(&spr_hero, player_x, player_y, TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
    SPR_setAnim(hero_sprite, 0u);
    SPR_update();
}

static void vid02_step(const CoreInputState *input, u32 game_frame)
{
    if ((input->held & CORE_BTN_LEFT) != 0u)
    {
        player_x = (s16)(player_x - 2);
        player_direction = 1u;
        animation_frame = (u8)(1u + ((game_frame >> 2) % 3u));
    }
    else if ((input->held & CORE_BTN_RIGHT) != 0u)
    {
        player_x = (s16)(player_x + 2);
        player_direction = 0u;
        animation_frame = (u8)(1u + ((game_frame >> 2) % 3u));
    }
    else
    {
        animation_frame = 0u;
    }

    if ((input->held & CORE_BTN_UP) != 0u)
    {
        player_y = (s16)(player_y - 2);
    }
    else if ((input->held & CORE_BTN_DOWN) != 0u)
    {
        player_y = (s16)(player_y + 2);
    }
}

static void vid02_draw(void)
{
    if (hero_sprite != NULL)
    {
        SPR_setPosition(hero_sprite, player_x, player_y);
        SPR_setHFlip(hero_sprite, player_direction != 0u);
        SPR_setFrame(hero_sprite, animation_frame);
        SPR_update();
    }
}

static void vid02_close(void)
{
    if (hero_sprite != NULL)
    {
        SPR_releaseSprite(hero_sprite);
        hero_sprite = NULL;
    }
    SPR_end();
}

static const AutoSeqSegment vid02_auto_seq[] = {
    {0u, 0u},
    {10u, CORE_BTN_RIGHT},
    {40u, CORE_BTN_LEFT},
    {70u, 0u},
};

const ScenarioDesc scn_vid02 = {
    "VID-02",   2u,          TXT_LIST_VID02, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid02_auto_seq,
    4u,         80u,         vid02_open,     vid02_step,
    vid02_draw, vid02_close,
};
