#include "crc32.h"
#include "public_vars.h"
#include "unity.h"

void setUp(void) {}

void tearDown(void) {}

static void test_crc32_standard_vector(void)
{
    const uint8_t msg[] = {'1', '2', '3', '4', '5', '6', '7', '8', '9'};
    TEST_ASSERT_EQUAL_HEX32(0xCBF43926u, core_crc32(msg, 9u));
}

static void test_public_vars_crc32_excludes_globals(void)
{
    CorePublicRam a;
    CorePublicRam b;

    core_public_vars_reset_scenario(&a, 0x12345678u);
    a.scenario_id = 26u;
    a.game_state = 2u;
    a.score = 150u;
    a.frame_counter = 10u;
    a.game_frames = 5u;
    a.lag_frames = 0u;
    a.video_pal = 0u;
    a.language = 0u;

    b = a;
    b.frame_counter = 9999u;
    b.game_frames = 4444u;
    b.lag_frames = 3u;
    b.video_pal = 1u;
    b.language = 1u;

    TEST_ASSERT_EQUAL_HEX32(core_public_vars_crc32(&a), core_public_vars_crc32(&b));

    b.score = 200u;
    TEST_ASSERT_NOT_EQUAL(core_public_vars_crc32(&a), core_public_vars_crc32(&b));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_crc32_standard_vector);
    RUN_TEST(test_public_vars_crc32_excludes_globals);
    return UNITY_END();
}
