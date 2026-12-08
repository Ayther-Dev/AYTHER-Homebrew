#include "unity.h"
#include "counters.h"

void setUp(void) {}
void tearDown(void) {}

/* T-0.42: Wrap-around of frame_counter/game_frames, lag_frames saturation, and pause freeze. */
void test_counters_wrap_and_saturation(void)
{
    CoreCounters c = {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFEu};

    core_counters_tick_vblank(&c);
    TEST_ASSERT_EQUAL_HEX32(0u, c.frame_counter);

    core_counters_tick_logic(&c, false);
    TEST_ASSERT_EQUAL_HEX32(0u, c.game_frames);

    core_counters_add_lag(&c, 5u);
    TEST_ASSERT_EQUAL_HEX16(0xFFFFu, c.lag_frames);
}

void test_counters_pause_10_frames(void)
{
    CoreCounters c = {100u, 50u, 0u};

    for (int i = 0; i < 10; i++)
    {
        core_counters_tick_vblank(&c);
        core_counters_tick_logic(&c, true);
    }

    TEST_ASSERT_EQUAL_UINT32(110u, c.frame_counter);
    TEST_ASSERT_EQUAL_UINT32(50u, c.game_frames);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_counters_wrap_and_saturation);
    RUN_TEST(test_counters_pause_10_frames);
    return UNITY_END();
}
