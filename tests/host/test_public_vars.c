#include "unity.h"
#include "public_vars.h"
#include "scenario_sm.h"

void setUp(void) {}
void tearDown(void) {}

/* T-0.43: Clamping out-of-range rw variables and restoring ro variables. */
void test_public_vars_clamp_and_restore_ro(void)
{
    CorePublicRam ram = {0};
    CorePublicRam shadow = {0};

    core_public_vars_reset_scenario(&ram, 0x00C0FFEEu);
    shadow = ram;
    shadow.game_state = (uint8_t)CORE_STATE_TEST;
    shadow.scenario_id = 14u;

    /* Simulate external writes: player_health = 200 (out of range), game_state = 99 (ro) */
    ram.player_health = 200u;
    ram.game_state = 99u;
    ram.scenario_id = 255u;

    core_public_vars_sanitize(&ram, &shadow);

    TEST_ASSERT_EQUAL_UINT8(8u, ram.player_health);
    TEST_ASSERT_EQUAL_UINT8((uint8_t)CORE_STATE_TEST, ram.game_state);
    TEST_ASSERT_EQUAL_UINT8(14u, ram.scenario_id);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_public_vars_clamp_and_restore_ro);
    return UNITY_END();
}
