#ifndef AYTHER_CORE_COUNTERS_H
#define AYTHER_CORE_COUNTERS_H

#include <stdbool.h>
#include <stdint.h>

typedef struct
{
    uint32_t frame_counter;
    uint32_t game_frames;
    uint16_t lag_frames;
} CoreCounters;

/* Reset scenario-local counters while preserving global frame_counter. */
void core_counters_reset_scenario(CoreCounters *c);

/* Increment global frame_counter (wraps cleanly from 0xFFFFFFFF to 0). */
void core_counters_tick_vblank(CoreCounters *c);

/* Increment game_frames when not paused (wraps cleanly from 0xFFFFFFFF to 0). */
void core_counters_tick_logic(CoreCounters *c, bool paused);

/* Saturating increment of lag_frames up to 0xFFFF. */
void core_counters_add_lag(CoreCounters *c, uint16_t missed_vblanks);

#endif
