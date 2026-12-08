#include "public_vars.h"
#include "scenario_sm.h"

void core_public_vars_reset_scenario(CorePublicRam *ram, uint32_t scenario_seed)
{
    ram->game_state = (uint8_t)CORE_STATE_MENU;
    ram->scenario_id = 0;
    ram->player_x = 0;
    ram->player_y = 0;
    ram->player_health = CORE_PLAYER_HEALTH_MAX;
    ram->player_action = 0;
    ram->player_direction = 0;
    ram->animation_frame = 0;
    ram->enemy_count = 0;
    ram->reserved_pad0 = 0;
    ram->score = 0;
    ram->rng_seed = scenario_seed;
    ram->game_frames = 0;
    ram->lag_frames = 0;
    ram->moves_done = 0;
    ram->sprite_context = 0;
}

void core_public_vars_sanitize(CorePublicRam *ram, const CorePublicRam *shadow_ro)
{
    /* Clamp read-write variables (CA-09.7, CL-14). */
    if (ram->player_health > CORE_PLAYER_HEALTH_MAX)
    {
        ram->player_health = CORE_PLAYER_HEALTH_MAX;
    }

    /* Rewrite read-only variables from authoritative shadow state (CA-09.6, CL-15). */
    ram->game_state = shadow_ro->game_state;
    ram->scenario_id = shadow_ro->scenario_id;
    ram->player_action = shadow_ro->player_action;
    ram->player_direction = shadow_ro->player_direction;
    ram->animation_frame = shadow_ro->animation_frame;
    ram->enemy_count = shadow_ro->enemy_count;
    ram->frame_counter = shadow_ro->frame_counter;
    ram->game_frames = shadow_ro->game_frames;
    ram->lag_frames = shadow_ro->lag_frames;
    ram->moves_done = shadow_ro->moves_done;
    ram->sprite_context = shadow_ro->sprite_context;
    ram->video_pal = shadow_ro->video_pal;
    ram->language = shadow_ro->language;
}
