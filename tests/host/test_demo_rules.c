/* Covers: CA-10.4.1, CA-10.4.2, CA-10.6.3, CL-18, CL-19, CL-20, CL-21, CL-22, CA-09.1..CA-09.6 */
#include "demo_rules.h"
#include "unity.h"

void setUp(void) {}

void tearDown(void) {}

static void test_damage_saturates_at_zero_and_mutual_hit(void)
{
    TEST_ASSERT_EQUAL_UINT8(0u, core_demo_apply_damage(1u, 5u));
    TEST_ASSERT_EQUAL_UINT8(0u, core_demo_apply_damage(0u, 1u));

    CoreDemoState s;
    core_demo_init(&s);
    s.player_x = 200;
    s.enemies[0].active = true;
    s.enemies[0].x = 216;
    s.enemies[0].hp = 2u;
    s.enemies[0].attack_timer = 7u;
    s.enemies[0].hit_applied = false;
    s.active_enemy_count = 1u;

    CoreInputState in = {0};
    in.pressed = CORE_BTN_A;
    in.held = CORE_BTN_A;

    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_UINT8(7u, s.player_hp);
    TEST_ASSERT_EQUAL_UINT8(1u, s.enemies[0].hp);
}

static void test_moves_done_walk_run_31_vs_32_and_jump_on_land(void)
{
    CoreDemoState s;
    core_demo_init(&s);
    CoreInputState in = {0};

    /* 15 frames of walk right (speed 2) = 30 px -> walk NOT done yet */
    in.held = CORE_BTN_RIGHT;
    for (int i = 0; i < 15; i++)
    {
        core_demo_step(&s, &in);
    }
    TEST_ASSERT_EQUAL_UINT8(0u, s.moves_done & DEMO_MOVE_WALK);

    /* 1 more frame = 32 px -> walk DONE */
    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_UINT8(DEMO_MOVE_WALK, s.moves_done & DEMO_MOVE_WALK);

    /* Jump: pressing B airborne does NOT mark jump until landing */
    in.held = 0u;
    in.pressed = CORE_BTN_B;
    core_demo_step(&s, &in);
    TEST_ASSERT_FALSE(s.on_ground);
    TEST_ASSERT_EQUAL_UINT8(0u, s.moves_done & DEMO_MOVE_JUMP);

    in.pressed = 0u;
    while (!s.on_ground)
    {
        core_demo_step(&s, &in);
    }
    TEST_ASSERT_EQUAL_UINT8(DEMO_MOVE_JUMP, s.moves_done & DEMO_MOVE_JUMP);
}

static void test_damage_before_defeat_before_completion_order(void)
{
    CoreDemoState s;
    core_demo_init(&s);
    s.player_hp = 1u;
    s.moves_done = DEMO_MOVE_WALK | DEMO_MOVE_RUN | DEMO_MOVE_JUMP;
    s.attack_timer = 1u; /* finishes this frame -> would complete 4th move */

    /* Enemy lands a hit in the exact same frame */
    s.player_x = 200;
    s.enemies[0].active = true;
    s.enemies[0].x = 216;
    s.enemies[0].attack_timer = 7u;
    s.enemies[0].hit_applied = false;
    s.active_enemy_count = 1u;

    CoreInputState in = {0};
    DemoOutcome out = core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_INT(DEMO_OUTCOME_DEFEAT, out);
    TEST_ASSERT_EQUAL_UINT8(0u, s.player_hp);
}

static void test_scoring_item_and_enemy_defeat(void)
{
    CoreDemoState s;
    core_demo_init(&s);
    s.player_x = s.item_x;
    s.player_y = DEMO_GROUND_Y;

    CoreInputState in = {0};
    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_UINT32(DEMO_SCORE_ITEM, s.score);

    s.enemies[0].active = true;
    s.enemies[0].x = s.player_x + 16;
    s.enemies[0].hp = 1u;
    s.active_enemy_count = 1u;
    in.pressed = CORE_BTN_A;
    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_UINT32(DEMO_SCORE_ITEM + DEMO_SCORE_ENEMY, s.score);
}

static void test_enemy_ai_range_24_vs_25_and_spawn_cap_and_bounds(void)
{
    TEST_ASSERT_FALSE(
        core_demo_enemy_in_attack_range(125, DEMO_ENEMY_GROUND_Y, 100, DEMO_GROUND_Y));
    TEST_ASSERT_TRUE(core_demo_enemy_in_attack_range(124, DEMO_ENEMY_GROUND_Y, 100, DEMO_GROUND_Y));

    CoreDemoState s;
    core_demo_init(&s);
    s.player_x = 1200;
    CoreInputState in = {0};
    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_UINT8(2u, s.active_enemy_count);

    /* Level bounds & camera clamp */
    TEST_ASSERT_EQUAL_INT16(0, core_demo_clamp_camera(0));
    TEST_ASSERT_EQUAL_INT16(DEMO_MAX_CAMERA_X, core_demo_clamp_camera(DEMO_MAX_PLAYER_X));

    s.player_x = 0;
    in.held = CORE_BTN_LEFT;
    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_INT16(0, s.player_x);

    s.player_x = DEMO_MAX_PLAYER_X;
    in.held = CORE_BTN_RIGHT;
    core_demo_step(&s, &in);
    TEST_ASSERT_EQUAL_INT16(DEMO_MAX_PLAYER_X, s.player_x);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_damage_saturates_at_zero_and_mutual_hit);
    RUN_TEST(test_moves_done_walk_run_31_vs_32_and_jump_on_land);
    RUN_TEST(test_damage_before_defeat_before_completion_order);
    RUN_TEST(test_scoring_item_and_enemy_defeat);
    RUN_TEST(test_enemy_ai_range_24_vs_25_and_spawn_cap_and_bounds);
    return UNITY_END();
}
