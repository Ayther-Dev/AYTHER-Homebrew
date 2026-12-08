#include "scenario_sm.h"

void core_sm_open(CoreScenarioSm *sm, CoreInputState *manual_input, CoreInputState *auto_input,
                  uint8_t scenario_id, bool is_auto, bool is_demo, uint32_t seed,
                  uint16_t current_raw)
{
    sm->scenario_id = scenario_id;
    sm->is_auto = is_auto;
    sm->is_demo = is_demo;
    sm->paused = false;
    sm->auto_frame = 0;
    sm->seed = seed;
    sm->state = is_demo ? CORE_STATE_DEMO_PLAY : CORE_STATE_TEST;

    core_input_reset(manual_input, current_raw);
    core_input_reset(auto_input, 0);
}

void core_sm_restart(CoreScenarioSm *sm, CoreInputState *manual_input, CoreInputState *auto_input,
                     uint16_t current_raw)
{
    sm->paused = false;
    sm->auto_frame = 0;
    sm->state = sm->is_demo ? CORE_STATE_DEMO_PLAY : CORE_STATE_TEST;

    core_input_reset(manual_input, current_raw);
    core_input_reset(auto_input, 0);
}

void core_sm_exit(CoreScenarioSm *sm)
{
    sm->state = CORE_STATE_MENU;
    sm->scenario_id = 0;
    sm->paused = false;
    sm->auto_frame = 0;
}

CoreSmAction core_sm_step(CoreScenarioSm *sm, CoreInputState *manual_input,
                          CoreInputState *auto_input, uint16_t manual_raw, uint16_t auto_raw,
                          const CoreInputState **active_scenario_input)
{
    CoreCommandResult cmd;
    bool allow_pause =
        sm->is_demo && (sm->state == CORE_STATE_DEMO_PLAY || sm->state == CORE_STATE_DEMO_PAUSE);

    core_input_update(manual_input, manual_raw);
    cmd = core_input_eval_commands(manual_input, allow_pause, sm->is_auto);

    if (cmd.exit_to_menu)
    {
        core_sm_exit(sm);
        *active_scenario_input = manual_input;
        return CORE_SM_ACTION_EXIT_TO_MENU;
    }

    if (cmd.restart)
    {
        core_sm_restart(sm, manual_input, auto_input, manual_raw);
        *active_scenario_input = sm->is_auto ? auto_input : manual_input;
        return CORE_SM_ACTION_RESTART;
    }

    if (cmd.toggle_pause)
    {
        sm->paused = !sm->paused;
        sm->state = sm->paused ? CORE_STATE_DEMO_PAUSE : CORE_STATE_DEMO_PLAY;
    }

    if (sm->is_auto)
    {
        core_input_update(auto_input, auto_raw);
        if (!sm->paused)
        {
            sm->auto_frame++;
        }
        *active_scenario_input = auto_input;
    }
    else
    {
        *active_scenario_input = manual_input;
    }

    return CORE_SM_ACTION_NONE;
}
