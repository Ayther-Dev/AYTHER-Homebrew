#ifndef AYTHER_PUBLIC_RAM_H
#define AYTHER_PUBLIC_RAM_H

#include <types.h>
#include "../core/public_vars.h"

extern volatile u8 game_state;
extern volatile u8 scenario_id;
extern volatile s16 player_x;
extern volatile s16 player_y;
extern volatile u8 player_health;
extern volatile u8 player_action;
extern volatile u8 player_direction;
extern volatile u8 animation_frame;
extern volatile u8 enemy_count;
extern volatile u32 score;
extern volatile u32 rng_seed;
extern volatile u32 frame_counter;
extern volatile u32 game_frames;
extern volatile u16 lag_frames;
extern volatile u8 moves_done;
extern volatile u8 sprite_context;
extern volatile u8 video_pal;
extern volatile u8 language;

/* Initialize all 18 public RAM variables to boot rest values (CA-01.5, CA-09.1). */
void public_ram_init(u8 is_pal);

/* Reset non-global public variables to scenario rest values (CA-09.5). */
void public_ram_reset_scenario(u32 seed);

/* Clamp RW public variables to their valid ranges (CA-09.7, CL-14). */
void public_ram_sanitize_rw(void);

/* Capture current public RAM into a CorePublicRam struct (for CRC-32). */
void public_ram_to_core(CorePublicRam *out);

#endif
