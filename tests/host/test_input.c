#include "unity.h"
#include "input.h"

void setUp(void) {}
void tearDown(void) {}

/* T-0.36: A already held on open does not act until released and pressed again. */
void test_suppressed_button_on_open_requires_new_press(void)
{
    CoreInputState in;
    core_input_reset(&in, CORE_BTN_A);

    core_input_update(&in, CORE_BTN_A);
    TEST_ASSERT_EQUAL_UINT16(0, in.held);
    TEST_ASSERT_EQUAL_UINT16(0, in.pressed);

    /* Release A */
    core_input_update(&in, 0);
    TEST_ASSERT_EQUAL_UINT16(0, in.held);
    TEST_ASSERT_EQUAL_UINT16(0, in.released);

    /* Press A again */
    core_input_update(&in, CORE_BTN_A);
    TEST_ASSERT_EQUAL_UINT16(CORE_BTN_A, in.held);
    TEST_ASSERT_EQUAL_UINT16(CORE_BTN_A, in.pressed);
}

/* T-0.37: Opposing D-pad directions cancel each other out. */
void test_opposing_directions_cancel_out(void)
{
    CoreInputState in;
    core_input_reset(&in, 0);

    core_input_update(&in, CORE_BTN_LEFT | CORE_BTN_RIGHT);
    TEST_ASSERT_EQUAL_UINT16(0, in.held);

    core_input_update(&in, CORE_BTN_UP | CORE_BTN_DOWN | CORE_BTN_A);
    TEST_ASSERT_EQUAL_UINT16(CORE_BTN_A, in.held);
}

/* T-0.38: Start + A exits, Start + C restarts, exit wins on same frame. */
void test_start_combos_and_exit_priority(void)
{
    CoreInputState in;
    CoreCommandResult cmd;

    /* Start held, then A pressed -> exit, no pause */
    core_input_reset(&in, 0);
    core_input_update(&in, CORE_BTN_START);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.exit_to_menu);

    core_input_update(&in, CORE_BTN_START | CORE_BTN_A);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_TRUE(cmd.exit_to_menu);
    TEST_ASSERT_FALSE(cmd.restart);
    TEST_ASSERT_FALSE(cmd.toggle_pause);

    /* Releasing Start after Start + A does not toggle pause */
    core_input_update(&in, 0);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.toggle_pause);

    /* Start + C -> restart */
    core_input_reset(&in, 0);
    core_input_update(&in, CORE_BTN_START);
    core_input_eval_commands(&in, true, false);
    core_input_update(&in, CORE_BTN_START | CORE_BTN_C);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.exit_to_menu);
    TEST_ASSERT_TRUE(cmd.restart);

    /* Start + A + C on same frame -> exit wins */
    core_input_reset(&in, 0);
    core_input_update(&in, CORE_BTN_START);
    core_input_eval_commands(&in, true, false);
    core_input_update(&in, CORE_BTN_START | CORE_BTN_A | CORE_BTN_C);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_TRUE(cmd.exit_to_menu);
    TEST_ASSERT_FALSE(cmd.restart);
}

/* T-0.39: Pause on Start release without A/C, and A pressed before Start. */
void test_pause_on_start_release_and_a_before_start(void)
{
    CoreInputState in;
    CoreCommandResult cmd;

    /* Simple Start press & release toggles pause */
    core_input_reset(&in, 0);
    core_input_update(&in, CORE_BTN_START);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.toggle_pause);

    core_input_update(&in, 0);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_TRUE(cmd.toggle_pause);

    /* CL-11: A pressed before Start -> attack, then pause on Start release, no exit */
    core_input_reset(&in, 0);
    core_input_update(&in, CORE_BTN_A);
    TEST_ASSERT_TRUE((in.pressed & CORE_BTN_A) != 0);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.exit_to_menu);

    core_input_update(&in, CORE_BTN_A | CORE_BTN_START);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.exit_to_menu);

    core_input_update(&in, CORE_BTN_A);
    cmd = core_input_eval_commands(&in, true, false);
    TEST_ASSERT_FALSE(cmd.exit_to_menu);
    TEST_ASSERT_TRUE(cmd.toggle_pause);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_suppressed_button_on_open_requires_new_press);
    RUN_TEST(test_opposing_directions_cancel_out);
    RUN_TEST(test_start_combos_and_exit_priority);
    RUN_TEST(test_pause_on_start_release_and_a_before_start);
    return UNITY_END();
}
