#ifndef AYTHER_CORE_DEMO_RULES_H
#define AYTHER_CORE_DEMO_RULES_H

#include <stdbool.h>
#include <stdint.h>

#include "input.h"

#define DEMO_LEVEL_WIDTH 1280
#define DEMO_SCREEN_WIDTH 320
#define DEMO_HERO_WIDTH 32
#define DEMO_ENEMY_WIDTH 32
#define DEMO_MAX_PLAYER_X (DEMO_LEVEL_WIDTH - DEMO_HERO_WIDTH)
#define DEMO_MAX_ENEMY_X (DEMO_LEVEL_WIDTH - DEMO_ENEMY_WIDTH)
#define DEMO_MAX_CAMERA_X (DEMO_LEVEL_WIDTH - DEMO_SCREEN_WIDTH)

#define DEMO_GROUND_Y 128
#define DEMO_ENEMY_GROUND_Y 144

#define DEMO_ATTACK_RANGE 24
#define DEMO_HERO_ATTACK_RANGE 36
#define DEMO_TOTAL_ENEMIES 3u
#define DEMO_MAX_ACTIVE_ENEMIES 2u

#define DEMO_MOVE_WALK 0x01u
#define DEMO_MOVE_RUN 0x02u
#define DEMO_MOVE_ATTACK 0x04u
#define DEMO_MOVE_JUMP 0x08u
#define DEMO_ALL_MOVES 0x0Fu

#define DEMO_SCORE_ITEM 100u
#define DEMO_SCORE_ENEMY 50u

typedef enum
{
    DEMO_ACT_IDLE = 0,
    DEMO_ACT_WALK = 1,
    DEMO_ACT_RUN = 2,
    DEMO_ACT_ATTACK = 3,
    DEMO_ACT_JUMP = 4,
    DEMO_ACT_HIT = 5,
    DEMO_ACT_DEATH = 6
} DemoAction;

typedef enum
{
    DEMO_OUTCOME_ONGOING = 0,
    DEMO_OUTCOME_COMPLETE = 1,
    DEMO_OUTCOME_DEFEAT = 2
} DemoOutcome;

typedef struct
{
    bool active;
    bool defeated;
    int16_t x;
    int16_t y;
    uint8_t hp;
    uint8_t dir;
    uint8_t anim_tick;
    uint8_t attack_timer;
    uint8_t attack_cooldown;
    uint8_t hit_timer;
    bool hit_applied;
} DemoEnemy;

typedef struct
{
    int16_t player_x;
    int16_t player_y;
    int16_t player_vy;
    int16_t camera_x;
    uint8_t player_hp;
    uint8_t player_dir;
    DemoAction player_action;
    uint8_t anim_frame;
    uint8_t anim_tick;

    uint16_t walk_dist;
    uint16_t run_dist;
    uint8_t attack_timer;
    bool attack_hit_applied;
    uint8_t hit_timer;
    bool on_ground;
    uint8_t moves_done;

    bool item_active;
    int16_t item_x;
    int16_t item_y;

    DemoEnemy enemies[DEMO_TOTAL_ENEMIES];
    uint8_t next_spawn_idx;
    uint8_t active_enemy_count;
    uint32_t score;
    DemoOutcome outcome;

    /* Per-frame event flags for audio/VFX triggers */
    bool ev_player_hit;
    bool ev_enemy_hit;
    bool ev_enemy_defeated;
    bool ev_player_attack;
    bool ev_item_collected;
    bool ev_player_defeated;
} CoreDemoState;

/* Initialize playable demo state to rest values. */
void core_demo_init(CoreDemoState *s);

/* Saturating damage helper: subtracts dmg without underflowing below 0. */
uint8_t core_demo_apply_damage(uint8_t hp, uint8_t dmg);

/* Clamp camera X so it tracks player_x centered and stops at [0, 960]. */
int16_t core_demo_clamp_camera(int16_t player_x);

/* Check if an enemy at ex/ey should attack player at px/py (<= 24 px, same height). */
bool core_demo_enemy_in_attack_range(int16_t ex, int16_t ey, int16_t px, int16_t py);

/* Advance one frame of demo logic: movement, AI, combat, scoring, and outcome. */
DemoOutcome core_demo_step(CoreDemoState *s, const CoreInputState *input);

#endif
