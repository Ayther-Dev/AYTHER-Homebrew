#include "unity.h"
#include "scenario_sm.h"

void setUp(void) {}
void tearDown(void) {}

/* T-0.40: Auto mode restarts sequence on Start+C and ignores plain Start/manual inputs. */
void test_auto_mode_restart_and_start_ignored(void)
{
    CoreScenarioSm sm;
    CoreInputState manual_in;
    CoreInputState auto_in;
    const CoreInputState *active_in = NULL;
    CoreSmAction act;

    core_sm_open(&sm, &manual_in, &auto_in, 14, true, true, 0x00C0FFEEu, 0);
    TEST_ASSERT_EQUAL(CORE_STATE_DEMO_PLAY, sm.state);
    TEST_ASSERT_EQUAL_UINT32(0, sm.auto_frame);

    /* Advance 3 frames with manual Start pressed & released -> ignored (no pause) */
    act = core_sm_step(&sm, &manual_in, &auto_in, CORE_BTN_START, CORE_BTN_RIGHT, &active_in);
    TEST_ASSERT_EQUAL(CORE_SM_ACTION_NONE, act);
    TEST_ASSERT_EQUAL_UINT16(CORE_BTN_RIGHT, active_in->held);

    act = core_sm_step(&sm, &manual_in, &auto_in, 0, CORE_BTN_RIGHT, &active_in);
    TEST_ASSERT_EQUAL(CORE_SM_ACTION_NONE, act);
    TEST_ASSERT_FALSE(sm.paused);
    TEST_ASSERT_EQUAL(CORE_STATE_DEMO_PLAY, sm.state);
    TEST_ASSERT_EQUAL_UINT32(2, sm.auto_frame);

    /* Start + C restarts auto sequence from frame 0 */
    core_sm_step(&sm, &manual_in, &auto_in, CORE_BTN_START, 0, &active_in);
    act = core_sm_step(&sm, &manual_in, &auto_in, CORE_BTN_START | CORE_BTN_C, 0, &active_in);
    TEST_ASSERT_EQUAL(CORE_SM_ACTION_RESTART, act);
    TEST_ASSERT_EQUAL_UINT32(0, sm.auto_frame);
    TEST_ASSERT_FALSE(sm.paused);
    TEST_ASSERT_TRUE(sm.is_auto);

    /* Release buttons after restart, then Start + A exits to menu */
    core_sm_step(&sm, &manual_in, &auto_in, 0, 0, &active_in);
    core_sm_step(&sm, &manual_in, &auto_in, CORE_BTN_START, 0, &active_in);
    act = core_sm_step(&sm, &manual_in, &auto_in, CORE_BTN_START | CORE_BTN_A, 0, &active_in);
    TEST_ASSERT_EQUAL(CORE_SM_ACTION_EXIT_TO_MENU, act);
    TEST_ASSERT_EQUAL(CORE_STATE_MENU, sm.state);
    TEST_ASSERT_EQUAL_UINT8(0, sm.scenario_id);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_auto_mode_restart_and_start_ignored);
    return UNITY_END();
}
