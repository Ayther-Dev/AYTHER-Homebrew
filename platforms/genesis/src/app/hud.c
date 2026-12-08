#include "hud.h"

#include <genesis.h>
#include "resources.h"
#include "../platform/ui_text.h"

#define HUD_TILE_HEALTH (UI_FONT_TILE_BASE + 128u)
#define HUD_TILE_ICONS (HUD_TILE_HEALTH + 2u)
#define HUD_SCORE_COL 8u
#define HUD_SCORE_ROW 2u
#define HUD_HP_COL 20u
#define HUD_HP_ROW 2u
#define HUD_MOVES_COL 8u
#define HUD_MOVES_ROW 4u

static VDPPlane hud_plane = BG_A;
static u8 prev_digits[6];
static u8 prev_hp = 0xFFu;
static u8 prev_moves = 0xFFu;

static void score_to_digits(u32 val, u8 out_digits[6])
{
    u8 idx;
    for (idx = 0u; idx < 6u; idx++)
    {
        out_digits[5u - idx] = (u8)(val % 10u);
        val /= 10u;
    }
}

void hud_init_on(u16 plane, u32 initial_score, u8 initial_hp, u8 initial_moves)
{
    u8 i;

    hud_plane = (VDPPlane)plane;
    PAL_setPalette(PAL1, title_img.palette->data, CPU);
    VDP_loadTileSet(&ts_hud_health, HUD_TILE_HEALTH, DMA);
    VDP_loadTileSet(&ts_hud_icons, HUD_TILE_ICONS, DMA);

    ui_text_draw(hud_plane, TXT_VID_HUD_SCORE, 2u, HUD_SCORE_ROW, PAL0);
    ui_text_draw(hud_plane, TXT_VID_HUD_HP, 17u, HUD_HP_ROW, PAL0);
    ui_text_draw(hud_plane, TXT_VID_HUD_MOVES, 2u, HUD_MOVES_ROW, PAL0);

    for (i = 0u; i < 6u; i++)
    {
        prev_digits[i] = 0xFFu;
    }
    prev_hp = 0xFFu;
    prev_moves = 0xFFu;

    hud_update_score(initial_score);
    hud_update_health(initial_hp);
    hud_update_moves(initial_moves);
}

void hud_init(u32 initial_score, u8 initial_hp, u8 initial_moves)
{
    hud_init_on((u16)BG_A, initial_score, initial_hp, initial_moves);
}

void hud_update_score(u32 new_score)
{
    u8 digits[6];
    u8 i;

    score_to_digits(new_score, digits);
    for (i = 0u; i < 6u; i++)
    {
        if (digits[i] != prev_digits[i])
        {
            u16 tile = (u16)(UI_FONT_TILE_BASE + ('0' - 0x20u) + digits[i]);
            VDP_setTileMapXY(hud_plane, TILE_ATTR_FULL(PAL0, 1, 0, 0, tile),
                             (u16)(HUD_SCORE_COL + i), HUD_SCORE_ROW);
            prev_digits[i] = digits[i];
        }
    }
}

void hud_update_health(u8 new_hp)
{
    u8 i;
    u8 clamped = (new_hp > 8u) ? 8u : new_hp;

    if (clamped == prev_hp)
    {
        return;
    }

    for (i = 0u; i < 8u; i++)
    {
        u8 was_full = (prev_hp != 0xFFu && i < prev_hp) ? 1u : 0u;
        u8 is_full = (i < clamped) ? 1u : 0u;

        if (prev_hp == 0xFFu || was_full != is_full)
        {
            u16 tile = (u16)(HUD_TILE_HEALTH + (is_full ? 0u : 1u));
            VDP_setTileMapXY(hud_plane, TILE_ATTR_FULL(PAL1, 1, 0, 0, tile), (u16)(HUD_HP_COL + i),
                             HUD_HP_ROW);
        }
    }
    prev_hp = clamped;
}

void hud_update_moves(u8 new_moves)
{
    u8 i;

    if (new_moves == prev_moves)
    {
        return;
    }

    for (i = 0u; i < 4u; i++)
    {
        u8 was_done = (prev_moves != 0xFFu && ((prev_moves >> i) & 1u) != 0u) ? 1u : 0u;
        u8 is_done = (((new_moves >> i) & 1u) != 0u) ? 1u : 0u;

        if (prev_moves == 0xFFu || was_done != is_done)
        {
            u16 tile = (u16)(HUD_TILE_ICONS + (is_done ? 1u : 0u));
            VDP_setTileMapXY(hud_plane, TILE_ATTR_FULL(PAL1, 1, 0, 0, tile),
                             (u16)(HUD_MOVES_COL + i * 2u), HUD_MOVES_ROW);
        }
    }
    prev_moves = new_moves;
}
