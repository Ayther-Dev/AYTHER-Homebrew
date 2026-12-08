#include "entities.h"
#include "unity.h"

void setUp(void) {}

void tearDown(void) {}

static void test_spawn_move_flip_hp_and_remove(void)
{
    CoreEntityPool pool;
    core_entities_init(&pool);
    TEST_ASSERT_EQUAL_UINT8(0u, pool.enemy_count);

    int8_t idx = core_entities_spawn(&pool, 100, 120, 4u, 0u);
    TEST_ASSERT_EQUAL_INT8(0, idx);
    TEST_ASSERT_EQUAL_UINT8(1u, pool.enemy_count);

    TEST_ASSERT_TRUE(core_entities_move(&pool, (uint8_t)idx, 12, -8));
    TEST_ASSERT_EQUAL_INT16(112, pool.items[0].x);
    TEST_ASSERT_EQUAL_INT16(112, pool.items[0].y);

    TEST_ASSERT_TRUE(core_entities_flip(&pool, (uint8_t)idx));
    TEST_ASSERT_EQUAL_UINT8(1u, pool.items[0].dir);

    TEST_ASSERT_TRUE(core_entities_set_hp(&pool, (uint8_t)idx, 2u));
    TEST_ASSERT_EQUAL_UINT8(2u, pool.items[0].hp);

    TEST_ASSERT_TRUE(core_entities_remove(&pool, (uint8_t)idx));
    TEST_ASSERT_FALSE(pool.items[0].active);
    TEST_ASSERT_EQUAL_UINT8(0u, pool.enemy_count);
}

static void test_ninth_entity_rejected_and_count_stays_8(void)
{
    CoreEntityPool pool;
    core_entities_init(&pool);

    for (uint8_t i = 0u; i < CORE_MAX_ENTITIES; i++)
    {
        int8_t idx = core_entities_spawn(&pool, (int16_t)(i * 20), 100, 3u, 0u);
        TEST_ASSERT_EQUAL_INT8((int8_t)i, idx);
    }
    TEST_ASSERT_EQUAL_UINT8(8u, pool.enemy_count);

    int8_t ninth = core_entities_spawn(&pool, 160, 100, 3u, 0u);
    TEST_ASSERT_EQUAL_INT8(-1, ninth);
    TEST_ASSERT_EQUAL_UINT8(8u, pool.enemy_count);

    TEST_ASSERT_TRUE(core_entities_remove(&pool, 3u));
    TEST_ASSERT_EQUAL_UINT8(7u, pool.enemy_count);

    int8_t respawn = core_entities_spawn(&pool, 80, 120, 5u, 1u);
    TEST_ASSERT_EQUAL_INT8(3, respawn);
    TEST_ASSERT_EQUAL_UINT8(8u, pool.enemy_count);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_spawn_move_flip_hp_and_remove);
    RUN_TEST(test_ninth_entity_rejected_and_count_stays_8);
    return UNITY_END();
}
