#include "entities.h"

static int16_t clamp_i16(int16_t v, int16_t lo, int16_t hi)
{
    if (v < lo)
    {
        return lo;
    }
    if (v > hi)
    {
        return hi;
    }
    return v;
}

void core_entities_init(CoreEntityPool *pool)
{
    if (!pool)
    {
        return;
    }

    pool->enemy_count = 0u;
    for (uint8_t i = 0u; i < CORE_MAX_ENTITIES; i++)
    {
        pool->items[i].active = false;
        pool->items[i].x = 0;
        pool->items[i].y = 0;
        pool->items[i].hp = 0u;
        pool->items[i].dir = 0u;
        pool->items[i].pose = 0u;
    }
}

int8_t core_entities_spawn(CoreEntityPool *pool, int16_t x, int16_t y, uint8_t hp, uint8_t dir)
{
    if (!pool || pool->enemy_count >= CORE_MAX_ENTITIES)
    {
        return -1;
    }

    for (uint8_t i = 0u; i < CORE_MAX_ENTITIES; i++)
    {
        if (!pool->items[i].active)
        {
            pool->items[i].active = true;
            pool->items[i].x = clamp_i16(x, CORE_ENTITY_MIN_X, CORE_ENTITY_MAX_X);
            pool->items[i].y = clamp_i16(y, CORE_ENTITY_MIN_Y, CORE_ENTITY_MAX_Y);
            pool->items[i].hp = hp;
            pool->items[i].dir = (dir != 0u) ? 1u : 0u;
            pool->items[i].pose = 0u;
            pool->enemy_count++;
            return (int8_t)i;
        }
    }

    return -1;
}

bool core_entities_move(CoreEntityPool *pool, uint8_t idx, int16_t dx, int16_t dy)
{
    if (!pool || idx >= CORE_MAX_ENTITIES || !pool->items[idx].active)
    {
        return false;
    }

    int32_t nx = (int32_t)pool->items[idx].x + (int32_t)dx;
    int32_t ny = (int32_t)pool->items[idx].y + (int32_t)dy;
    pool->items[idx].x = clamp_i16((int16_t)nx, CORE_ENTITY_MIN_X, CORE_ENTITY_MAX_X);
    pool->items[idx].y = clamp_i16((int16_t)ny, CORE_ENTITY_MIN_Y, CORE_ENTITY_MAX_Y);
    return true;
}

bool core_entities_flip(CoreEntityPool *pool, uint8_t idx)
{
    if (!pool || idx >= CORE_MAX_ENTITIES || !pool->items[idx].active)
    {
        return false;
    }

    pool->items[idx].dir = (pool->items[idx].dir == 0u) ? 1u : 0u;
    return true;
}

bool core_entities_set_hp(CoreEntityPool *pool, uint8_t idx, uint8_t hp)
{
    if (!pool || idx >= CORE_MAX_ENTITIES || !pool->items[idx].active)
    {
        return false;
    }

    pool->items[idx].hp = hp;
    return true;
}

bool core_entities_remove(CoreEntityPool *pool, uint8_t idx)
{
    if (!pool || idx >= CORE_MAX_ENTITIES || !pool->items[idx].active)
    {
        return false;
    }

    pool->items[idx].active = false;
    pool->items[idx].hp = 0u;
    if (pool->enemy_count > 0u)
    {
        pool->enemy_count--;
    }
    return true;
}
