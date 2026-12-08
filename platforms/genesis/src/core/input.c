#include "input.h"

uint16_t core_input_sanitize_axes(uint16_t mask)
{
    if ((mask & (CORE_BTN_UP | CORE_BTN_DOWN)) == (CORE_BTN_UP | CORE_BTN_DOWN))
    {
        mask &= (uint16_t) ~(CORE_BTN_UP | CORE_BTN_DOWN);
    }

    if ((mask & (CORE_BTN_LEFT | CORE_BTN_RIGHT)) == (CORE_BTN_LEFT | CORE_BTN_RIGHT))
    {
        mask &= (uint16_t) ~(CORE_BTN_LEFT | CORE_BTN_RIGHT);
    }

    return mask;
}

void core_input_reset(CoreInputState *state, uint16_t current_raw)
{
    state->raw = current_raw;
    state->held = 0;
    state->pressed = 0;
    state->released = 0;
    state->suppress_mask = current_raw;
    state->start_combo_used = false;
}

void core_input_update(CoreInputState *state, uint16_t raw)
{
    uint16_t prev_held = state->held;
    uint16_t effective;

    state->raw = raw;
    state->suppress_mask &= raw;

    effective = (uint16_t)(raw & (uint16_t)~state->suppress_mask);
    effective = core_input_sanitize_axes(effective);

    state->pressed = (uint16_t)(effective & (uint16_t)~prev_held);
    state->released = (uint16_t)(prev_held & (uint16_t)~effective);
    state->held = effective;
}

CoreCommandResult core_input_eval_commands(CoreInputState *state, bool allow_pause, bool is_auto)
{
    CoreCommandResult cmd = {false, false, false};
    bool start_held = (state->held & CORE_BTN_START) != 0;

    if (start_held)
    {
        bool a_pressed = (state->pressed & CORE_BTN_A) != 0;
        bool c_pressed = (state->pressed & CORE_BTN_C) != 0;

        if (a_pressed)
        {
            cmd.exit_to_menu = true;
            state->start_combo_used = true;
        }
        else if (c_pressed)
        {
            cmd.restart = true;
            state->start_combo_used = true;
        }
    }

    if ((state->released & CORE_BTN_START) != 0)
    {
        if (!state->start_combo_used && allow_pause && !is_auto)
        {
            cmd.toggle_pause = true;
        }
        state->start_combo_used = false;
    }

    return cmd;
}
