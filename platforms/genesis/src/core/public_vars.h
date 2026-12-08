#ifndef AYTHER_CORE_PUBLIC_VARS_H
#define AYTHER_CORE_PUBLIC_VARS_H

#include <stdint.h>

#define CORE_PLAYER_HEALTH_MAX 8u

/* Exact layout of the 18 public variables in CA-09.1 (256-byte fixed block). */
typedef struct
{
    uint8_t game_state;
    uint8_t scenario_id;
    int16_t player_x;
    int16_t player_y;
    uint8_t player_health;
    uint8_t player_action;
    uint8_t player_direction;
    uint8_t animation_frame;
    uint8_t enemy_count;
    uint8_t reserved_pad0;
    uint32_t score;
    uint32_t rng_seed;
    uint32_t frame_counter;
    uint32_t game_frames;
    uint16_t lag_frames;
    uint8_t moves_done;
    uint8_t sprite_context;
    uint8_t video_pal;
    uint8_t language;
} CorePublicRam;

/* Reset all non-global public variables to their rest values (CA-09.1, CA-09.5). */
void core_public_vars_reset_scenario(CorePublicRam *ram, uint32_t scenario_seed);

/* Clamp rw variables to valid ranges (CA-09.7) and restore ro variables (CA-09.6). */
void core_public_vars_sanitize(CorePublicRam *ram, const CorePublicRam *shadow_ro);

/* Compute IEEE CRC-32 of non-global public variables (CA-08.6.1). */
uint32_t core_public_vars_crc32(const CorePublicRam *ram);

#endif
