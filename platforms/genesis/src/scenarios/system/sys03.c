#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/entities.h"
#include "../../core/input.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"
#include "resources.h"

static CoreEntityPool sys03_pool;
static Sprite *sys03_sprites[CORE_MAX_ENTITIES];
static u8 sys03_limit_hit = 0u;

static void sync_sprites(void)
{
    for (u8 i = 0u; i < CORE_MAX_ENTITIES; i++)
    {
        if (sys03_pool.items[i].active && sys03_sprites[i] != NULL)
        {
            SPR_setPosition(sys03_sprites[i], sys03_pool.items[i].x, sys03_pool.items[i].y);
            SPR_setHFlip(sys03_sprites[i], sys03_pool.items[i].dir != 0u);
        }
    }
    SPR_update();
}

static void sys03_open(u32 seed)
{
    (void)seed;
    core_entities_init(&sys03_pool);
    sys03_limit_hit = 0u;
    for (u8 i = 0u; i < CORE_MAX_ENTITIES; i++)
    {
        sys03_sprites[i] = NULL;
    }

    SPR_init();
    PAL_setPalette(PAL1, spr_enemy.palette->data, CPU);

    ui_text_draw_ascii(BG_A, "SYS-03 ENTITY TEST", 2u, 1u, PAL0);
    ui_text_draw_ascii(BG_A, "A:SPAWN B:MOVE/FLIP C:DEL", 2u, 3u, PAL0);
    ui_text_draw_ascii(BG_A, "ENEMIES: 0", 2u, 5u, PAL0);
    enemy_count = 0u;
}

static void sys03_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        s16 sx = (s16)(24 + (sys03_pool.enemy_count % 4u) * 64);
        s16 sy = (s16)(72 + (sys03_pool.enemy_count / 4u) * 56);
        int8_t idx = core_entities_spawn(&sys03_pool, sx, sy, 3u, 0u);
        if (idx >= 0)
        {
            sys03_sprites[(u8)idx] = SPR_addSprite(&spr_enemy, sx, sy, TILE_ATTR(PAL1, 0, 0, 0));
            sys03_limit_hit = 0u;
        }
        else
        {
            sys03_limit_hit = 1u;
        }
    }
    else if ((input->pressed & CORE_BTN_B) != 0u)
    {
        for (u8 i = 0u; i < CORE_MAX_ENTITIES; i++)
        {
            if (sys03_pool.items[i].active)
            {
                core_entities_move(&sys03_pool, i, 8, 0);
                core_entities_flip(&sys03_pool, i);
                core_entities_set_hp(&sys03_pool, i, 2u);
            }
        }
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        u8 i = (u8)CORE_MAX_ENTITIES;
        while (i > 0u)
        {
            i--;
            if (sys03_pool.items[i].active)
            {
                core_entities_remove(&sys03_pool, i);
                if (sys03_sprites[i] != NULL)
                {
                    SPR_releaseSprite(sys03_sprites[i]);
                    sys03_sprites[i] = NULL;
                }
                sys03_limit_hit = 0u;
                break;
            }
        }
    }

    enemy_count = sys03_pool.enemy_count;
    sync_sprites();
}

static void sys03_draw(void)
{
    char buf[2] = {(char)('0' + sys03_pool.enemy_count), '\0'};
    ui_text_draw_ascii(BG_A, buf, 11u, 5u, PAL0);
    if (sys03_limit_hit != 0u)
    {
        ui_text_draw(BG_A, TXT_SYS_MAX8, 16u, 5u, PAL0);
    }
}

static void sys03_close(void)
{
    SPR_end();
    VDP_clearSprites();
    VDP_updateSprites(1u, DMA);
}

static const AutoSeqSegment sys03_auto_seq[] = {
    {0u, CORE_BTN_A},  {2u, 0u},          {4u, CORE_BTN_A},  {6u, 0u},          {8u, CORE_BTN_A},
    {10u, 0u},         {12u, CORE_BTN_A}, {14u, 0u},         {16u, CORE_BTN_A}, {18u, 0u},
    {20u, CORE_BTN_A}, {22u, 0u},         {24u, CORE_BTN_A}, {26u, 0u},         {28u, CORE_BTN_A},
    {30u, 0u},         {32u, CORE_BTN_B}, {34u, 0u},         {36u, CORE_BTN_A}, {38u, 0u},
};

const ScenarioDesc scn_sys03 = {
    "SYS-03",
    23u,
    TXT_LIST_SYS03,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys03_auto_seq,
    (u16)(sizeof(sys03_auto_seq) / sizeof(sys03_auto_seq[0])),
    45u,
    sys03_open,
    sys03_step,
    sys03_draw,
    sys03_close,
};
