#ifndef AYTHER_CORE_INPUT_H
#define AYTHER_CORE_INPUT_H

#include <stdbool.h>
#include <stdint.h>

#define CORE_BTN_UP (1u << 0)
#define CORE_BTN_DOWN (1u << 1)
#define CORE_BTN_LEFT (1u << 2)
#define CORE_BTN_RIGHT (1u << 3)
#define CORE_BTN_A (1u << 4)
#define CORE_BTN_B (1u << 5)
#define CORE_BTN_C (1u << 6)
#define CORE_BTN_START (1u << 7)

typedef struct
{
    uint16_t raw;
    uint16_t held;
    uint16_t pressed;
    uint16_t released;
    uint16_t suppress_mask;
    bool start_combo_used;
} CoreInputState;

typedef struct
{
    bool exit_to_menu;
    bool restart;
    bool toggle_pause;
} CoreCommandResult;

/* Cancel opposing D-pad directions (UP+DOWN or LEFT+RIGHT). */
uint16_t core_input_sanitize_axes(uint16_t mask);

/* Reset input state and suppress any buttons already held at entry/boot. */
void core_input_reset(CoreInputState *state, uint16_t current_raw);

/* Update held/pressed/released edges and release suppression once buttons lift. */
void core_input_update(CoreInputState *state, uint16_t raw);

/* Evaluate Start+A (exit), Start+C (restart), and Start release (pause). */
CoreCommandResult core_input_eval_commands(CoreInputState *state, bool allow_pause, bool is_auto);

#endif
