#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/input.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"

static const char *const k_state_names[7] = {
    "0: TITLE        ", "1: MENU         ", "2: TEST         ", "3: DEMO_PLAY    ",
    "4: DEMO_PAUSE   ", "5: DEMO_COMPLETE", "6: DEMO_DEFEAT  ",
};

static const u16 k_state_colors[7] = {
    0x000, 0x400, 0x040, 0x006, 0x440, 0x064, 0x604,
};

static u8 sys04_idx = 0u;

static void apply_state_view(void)
{
    game_state = sys04_idx;
    PAL_setColor(0u, k_state_colors[sys04_idx]);
}

static void sys04_open(u32 seed)
{
    (void)seed;
    sys04_idx = 0u;
    apply_state_view();
    ui_text_draw_ascii(BG_A, "SYS-04 GAME STATE", 2u, 2u, PAL0);
    ui_text_draw_ascii(BG_A, "A:NEXT  B:PREV", 2u, 4u, PAL0);
    ui_text_draw_ascii(BG_A, "SCENARIO_ID: 24", 2u, 8u, PAL0);
}

static void sys04_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        sys04_idx = (u8)((sys04_idx + 1u) % 7u);
    }
    else if ((input->pressed & CORE_BTN_B) != 0u)
    {
        sys04_idx = (sys04_idx == 0u) ? 6u : (u8)(sys04_idx - 1u);
    }
    apply_state_view();
}

static void sys04_draw(void)
{
    ui_text_draw_ascii(BG_A, k_state_names[sys04_idx], 2u, 6u, PAL0);
}

static void sys04_close(void)
{
    PAL_setColor(0u, 0x000);
}

static const AutoSeqSegment sys04_auto_seq[] = {
    {0u, 0u},          {6u, CORE_BTN_A},  {8u, 0u},          {12u, CORE_BTN_A}, {14u, 0u},
    {18u, CORE_BTN_A}, {20u, 0u},         {24u, CORE_BTN_A}, {26u, 0u},         {30u, CORE_BTN_A},
    {32u, 0u},         {36u, CORE_BTN_A}, {38u, 0u},
};

const ScenarioDesc scn_sys04 = {
    "SYS-04",
    24u,
    TXT_LIST_SYS04,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys04_auto_seq,
    (u16)(sizeof(sys04_auto_seq) / sizeof(sys04_auto_seq[0])),
    45u,
    sys04_open,
    sys04_step,
    sys04_draw,
    sys04_close,
};
