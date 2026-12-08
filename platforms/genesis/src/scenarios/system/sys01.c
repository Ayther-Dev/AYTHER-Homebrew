#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/input.h"
#include "../../platform/ui_text.h"

static u16 sys01_last_raw = 0xFFFFu;

static void draw_btn_state(const char *label, u8 pressed, u16 x, u16 y)
{
    ui_text_draw_ascii(BG_A, label, x, y, PAL0);
    ui_text_draw_ascii(BG_A, pressed ? "[ON ]" : "[OFF]", (u16)(x + 7u), y, PAL0);
}

static void sys01_open(u32 seed)
{
    (void)seed;
    sys01_last_raw = 0xFFFFu;
    ui_text_draw_ascii(BG_A, "SYS-01 INPUT TEST", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_SYS_EXIT_HINT, 2u, 22u, PAL0);
}

static void sys01_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if (input->raw != sys01_last_raw)
    {
        sys01_last_raw = input->raw;
        draw_btn_state("UP   :", (input->raw & CORE_BTN_UP) != 0u, 2u, 5u);
        draw_btn_state("DOWN :", (input->raw & CORE_BTN_DOWN) != 0u, 2u, 7u);
        draw_btn_state("LEFT :", (input->raw & CORE_BTN_LEFT) != 0u, 2u, 9u);
        draw_btn_state("RIGHT:", (input->raw & CORE_BTN_RIGHT) != 0u, 2u, 11u);
        draw_btn_state("BTN A:", (input->raw & CORE_BTN_A) != 0u, 20u, 5u);
        draw_btn_state("BTN B:", (input->raw & CORE_BTN_B) != 0u, 20u, 7u);
        draw_btn_state("BTN C:", (input->raw & CORE_BTN_C) != 0u, 20u, 9u);
        draw_btn_state("START:", (input->raw & CORE_BTN_START) != 0u, 20u, 11u);
    }
}

static void sys01_draw(void) {}

static void sys01_close(void) {}

static const AutoSeqSegment sys01_auto_seq[] = {
    {0u, 0u},
    {5u, CORE_BTN_LEFT | CORE_BTN_RIGHT},
    {15u, CORE_BTN_UP | CORE_BTN_A | CORE_BTN_B},
    {20u, 0u},
};

const ScenarioDesc scn_sys01 = {
    "SYS-01",
    21u,
    TXT_LIST_SYS01,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys01_auto_seq,
    (u16)(sizeof(sys01_auto_seq) / sizeof(sys01_auto_seq[0])),
    25u,
    sys01_open,
    sys01_step,
    sys01_draw,
    sys01_close,
};
