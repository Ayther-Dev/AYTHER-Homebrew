#include "public_ram.h"

#define PUB_VAR(slot, align_bytes)                                                                 \
    __attribute__((section(".public_ram." #slot), aligned(align_bytes), used))

PUB_VAR(01_game_state, 1) volatile u8 game_state;
PUB_VAR(02_scenario_id, 1) volatile u8 scenario_id;
PUB_VAR(03_player_x, 2) volatile s16 player_x;
PUB_VAR(04_player_y, 2) volatile s16 player_y;
PUB_VAR(05_player_health, 1) volatile u8 player_health;
PUB_VAR(06_player_action, 1) volatile u8 player_action;
PUB_VAR(07_player_direction, 1) volatile u8 player_direction;
PUB_VAR(08_animation_frame, 1) volatile u8 animation_frame;
PUB_VAR(09_enemy_count, 1) volatile u8 enemy_count;
PUB_VAR(10_score, 4) volatile u32 score;
PUB_VAR(11_rng_seed, 4) volatile u32 rng_seed;
PUB_VAR(12_frame_counter, 4) volatile u32 frame_counter;
PUB_VAR(13_game_frames, 4) volatile u32 game_frames;
PUB_VAR(14_lag_frames, 2) volatile u16 lag_frames;
PUB_VAR(15_moves_done, 1) volatile u8 moves_done;
PUB_VAR(16_sprite_context, 1) volatile u8 sprite_context;
PUB_VAR(17_video_pal, 1) volatile u8 video_pal;
PUB_VAR(18_language, 1) volatile u8 language;

void public_ram_init(u8 is_pal)
{
    game_state = 0; /* TITLE */
    scenario_id = 0;
    player_x = 0;
    player_y = 0;
    player_health = 8;
    player_action = 0;
    player_direction = 0;
    animation_frame = 0;
    enemy_count = 0;
    score = 0;
    rng_seed = 0;
    frame_counter = 0;
    game_frames = 0;
    lag_frames = 0;
    moves_done = 0;
    sprite_context = 0;
    video_pal = is_pal ? 1 : 0;
    language = 0; /* English */
}

void public_ram_reset_scenario(u32 seed)
{
    game_state = 1; /* MENU */
    scenario_id = 0;
    player_x = 0;
    player_y = 0;
    player_health = 8;
    player_action = 0;
    player_direction = 0;
    animation_frame = 0;
    enemy_count = 0;
    score = 0;
    rng_seed = seed;
    game_frames = 0;
    lag_frames = 0;
    moves_done = 0;
    sprite_context = 0;
}

void public_ram_sanitize_rw(void)
{
    if (player_health > CORE_PLAYER_HEALTH_MAX)
    {
        player_health = CORE_PLAYER_HEALTH_MAX;
    }
    if (player_action > 6u)
    {
        player_action = 6u;
    }
    if (player_direction > 1u)
    {
        player_direction = 1u;
    }
    if (enemy_count > 8u)
    {
        enemy_count = 8u;
    }
    if (sprite_context > 1u)
    {
        sprite_context = 1u;
    }
}

void public_ram_to_core(CorePublicRam *out)
{
    if (!out)
    {
        return;
    }

    out->game_state = game_state;
    out->scenario_id = scenario_id;
    out->player_x = player_x;
    out->player_y = player_y;
    out->player_health = player_health;
    out->player_action = player_action;
    out->player_direction = player_direction;
    out->animation_frame = animation_frame;
    out->enemy_count = enemy_count;
    out->reserved_pad0 = 0u;
    out->score = score;
    out->rng_seed = rng_seed;
    out->frame_counter = frame_counter;
    out->game_frames = game_frames;
    out->lag_frames = lag_frames;
    out->moves_done = moves_done;
    out->sprite_context = sprite_context;
    out->video_pal = video_pal;
    out->language = language;
}
