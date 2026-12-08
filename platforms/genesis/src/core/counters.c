#include "counters.h"

void core_counters_reset_scenario(CoreCounters *c)
{
    c->game_frames = 0;
    c->lag_frames = 0;
}

void core_counters_tick_vblank(CoreCounters *c)
{
    c->frame_counter = (uint32_t)(c->frame_counter + 1u);
}

void core_counters_tick_logic(CoreCounters *c, bool paused)
{
    if (!paused)
    {
        c->game_frames = (uint32_t)(c->game_frames + 1u);
    }
}

void core_counters_add_lag(CoreCounters *c, uint16_t missed_vblanks)
{
    uint32_t sum = (uint32_t)c->lag_frames + (uint32_t)missed_vblanks;
    if (sum > 0xFFFFu)
    {
        c->lag_frames = 0xFFFFu;
    }
    else
    {
        c->lag_frames = (uint16_t)sum;
    }
}
