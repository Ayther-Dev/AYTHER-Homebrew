#ifndef AYTHER_CORE_SCENARIO_SM_H
#define AYTHER_CORE_SCENARIO_SM_H

#include <stdbool.h>
#include <stdint.h>

#include "input.h"

typedef enum
{
    CORE_STATE_TITLE = 0,
    CORE_STATE_MENU = 1,
    CORE_STATE_TEST = 2,
    CORE_STATE_DEMO_PLAY = 3,
    CORE_STATE_DEMO_PAUSE = 4,
    CORE_STATE_DEMO_COMPLETE = 5,
    CORE_STATE_DEMO_DEFEAT = 6
} CoreGameState;

typedef enum
{
    CORE_SM_ACTION_NONE = 0,
    CORE_SM_ACTION_EXIT_TO_MENU = 1,
    CORE_SM_ACTION_RESTART = 2
} CoreSmAction;

typedef struct
{
    CoreGameState state;
    uint8_t scenario_id;
    bool is_auto;
    bool is_demo;
    bool paused;
    uint32_t auto_frame;
    uint32_t seed;
} CoreScenarioSm;

/* Open a scenario in manual or auto mode, suppressing already-held buttons. */
void core_sm_open(CoreScenarioSm *sm, CoreInputState *manual_input, CoreInputState *auto_input,
                  uint8_t scenario_id, bool is_auto, bool is_demo, uint32_t seed,
                  uint16_t current_raw);

/* Restart the active scenario in its current mode without resetting the console. */
void core_sm_restart(CoreScenarioSm *sm, CoreInputState *manual_input, CoreInputState *auto_input,
                     uint16_t current_raw);

/* Exit the active scenario back to the menu state. */
void core_sm_exit(CoreScenarioSm *sm);

/* Advance one frame of scenario lifecycle and return any exit/restart action. */
CoreSmAction core_sm_step(CoreScenarioSm *sm, CoreInputState *manual_input,
                          CoreInputState *auto_input, uint16_t manual_raw, uint16_t auto_raw,
                          const CoreInputState **active_scenario_input);

#endif
