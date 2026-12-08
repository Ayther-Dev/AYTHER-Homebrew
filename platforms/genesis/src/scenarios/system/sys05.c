#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/input.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"

static u8 sys05_sim_paused = 0u;

u8 sys05_is_sim_paused(void)
{
    return sys05_sim_paused;
}

static void fmt_u32_pad(char *buf, u32 v)
{
    for (u8 i = 0u; i < 8u; i++)
    {
        buf[7u - i] = (char)('0' + (v % 10u));
        v /= 10u;
    }
    buf[8] = '\0';
}

static void sys05_open(u32 seed)
{
    (void)seed;
    sys05_sim_paused = 0u;
    ui_text_draw_ascii(BG_A, "SYS-05 FRAME COUNTERS", 2u, 2u, PAL0);
    ui_text_draw_ascii(BG_A, "A:SIM PAUSE", 2u, 4u, PAL0);
}

static void sys05_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        sys05_sim_paused = (sys05_sim_paused == 0u) ? 1u : 0u;
    }
}

static void sys05_draw(void)
{
    char buf[9];

    ui_text_draw_ascii(BG_A, sys05_sim_paused ? "MODE: PAUSED" : "MODE: ACTIVE", 2u, 6u, PAL0);

    fmt_u32_pad(buf, frame_counter);
    ui_text_draw_ascii(BG_A, "FRAME_COUNTER:", 2u, 8u, PAL0);
    ui_text_draw_ascii(BG_A, buf, 17u, 8u, PAL0);

    fmt_u32_pad(buf, game_frames);
    ui_text_draw_ascii(BG_A, "GAME_FRAMES  :", 2u, 10u, PAL0);
    ui_text_draw_ascii(BG_A, buf, 17u, 10u, PAL0);

    fmt_u32_pad(buf, lag_frames);
    ui_text_draw_ascii(BG_A, "LAG_FRAMES   :", 2u, 12u, PAL0);
    ui_text_draw_ascii(BG_A, buf, 17u, 12u, PAL0);
}

static void sys05_close(void)
{
    sys05_sim_paused = 0u;
}

static const AutoSeqSegment sys05_auto_seq[] = {
    {0u, 0u}, {10u, CORE_BTN_A}, {12u, 0u}, {26u, CORE_BTN_A}, {28u, 0u},
};

const ScenarioDesc scn_sys05 = {
    "SYS-05",
    25u,
    TXT_LIST_SYS05,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys05_auto_seq,
    (u16)(sizeof(sys05_auto_seq) / sizeof(sys05_auto_seq[0])),
    35u,
    sys05_open,
    sys05_step,
    sys05_draw,
    sys05_close,
};
