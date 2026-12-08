#include "../scenario.h"

#include <genesis.h>
#include "../../app/hud.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"

static void vid10_open(u32 seed)
{
    (void)seed;
    score = 100u;
    player_health = 8u;
    moves_done = 0u;
    hud_init(score, player_health, moves_done);
    ui_text_draw_ascii(BG_A, "VID-10 HUD DELTA", 2u, 22u, PAL0);
}

static void vid10_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        score = (u32)(score + 50u);
    }
    if ((input->pressed & CORE_BTN_B) != 0u && player_health > 0u)
    {
        player_health--;
    }
    if ((input->pressed & CORE_BTN_C) != 0u)
    {
        moves_done = (u8)((moves_done + 1u) & 0x0Fu);
    }
}

static void vid10_draw(void)
{
    hud_update_score(score);
    hud_update_health(player_health);
    hud_update_moves(moves_done);
}

static void vid10_close(void)
{
    ui_text_clear_plane(BG_A);
}

static const AutoSeqSegment vid10_auto_seq[] = {
    {0u, 0u},  {10u, CORE_BTN_A}, {12u, 0u}, {20u, CORE_BTN_B},
    {22u, 0u}, {30u, CORE_BTN_C}, {32u, 0u},
};

const ScenarioDesc scn_vid10 = {
    "VID-10",   10u,         TXT_LIST_VID10, SCN_SEC_VIDEO,
    1u,         0u,          0x00C0FFEEu,    vid10_auto_seq,
    7u,         40u,         vid10_open,     vid10_step,
    vid10_draw, vid10_close,
};
