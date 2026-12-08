#ifndef AYTHER_CORE_ENTITIES_H
#define AYTHER_CORE_ENTITIES_H

#include <stdbool.h>
#include <stdint.h>

#define CORE_MAX_ENTITIES 8u
#define CORE_ENTITY_MIN_X 0
#define CORE_ENTITY_MAX_X 288
#define CORE_ENTITY_MIN_Y 32
#define CORE_ENTITY_MAX_Y 192

typedef struct
{
    bool active;
    int16_t x;
    int16_t y;
    uint8_t hp;
    uint8_t dir;
    uint8_t pose;
} CoreEntity;

typedef struct
{
    CoreEntity items[CORE_MAX_ENTITIES];
    uint8_t enemy_count;
} CoreEntityPool;

/* Reset all entity slots and set enemy_count to 0. */
void core_entities_init(CoreEntityPool *pool);

/* Spawn an entity in the first free slot; returns slot index 0..7 or -1 if full. */
int8_t core_entities_spawn(CoreEntityPool *pool, int16_t x, int16_t y, uint8_t hp, uint8_t dir);

/* Move an active entity by (dx, dy), clamped to valid screen bounds. */
bool core_entities_move(CoreEntityPool *pool, uint8_t idx, int16_t dx, int16_t dy);

/* Toggle facing direction (0 <-> 1) of an active entity. */
bool core_entities_flip(CoreEntityPool *pool, uint8_t idx);

/* Set health of an active entity (clamped to 0..255). */
bool core_entities_set_hp(CoreEntityPool *pool, uint8_t idx, uint8_t hp);

/* Remove an active entity and decrement enemy_count. */
bool core_entities_remove(CoreEntityPool *pool, uint8_t idx);

#endif
