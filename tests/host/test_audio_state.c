#include "audio_state.h"
#include "unity.h"

void setUp(void) {}

void tearDown(void) {}

static void test_init_defaults(void)
{
    CoreAudioState s;
    core_audio_state_init(&s);

    TEST_ASSERT_FALSE(s.playing);
    TEST_ASSERT_EQUAL_UINT8(CORE_AUDIO_TRACK_NONE, s.active_track);
    TEST_ASSERT_FALSE(core_audio_is_effective_muted(&s));
}

static void test_last_request_in_frame_wins(void)
{
    CoreAudioState s;
    core_audio_state_init(&s);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M01, false);
    core_audio_request_play(&s, CORE_AUDIO_TRACK_M02, false);

    CoreAudioCommit c = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_PLAY, c.action);
    TEST_ASSERT_EQUAL_UINT8(CORE_AUDIO_TRACK_M02, c.track_id);
    TEST_ASSERT_TRUE(s.playing);
    TEST_ASSERT_EQUAL_UINT8(CORE_AUDIO_TRACK_M02, s.active_track);
}

static void test_stop_overrides_earlier_play_in_same_frame(void)
{
    CoreAudioState s;
    core_audio_state_init(&s);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M01, false);
    core_audio_commit_frame(&s);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M02, false);
    core_audio_request_stop(&s);

    CoreAudioCommit c = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_STOP, c.action);
    TEST_ASSERT_FALSE(s.playing);
    TEST_ASSERT_EQUAL_UINT8(CORE_AUDIO_TRACK_NONE, s.active_track);
}

static void test_same_track_no_restart_does_not_retrigger(void)
{
    CoreAudioState s;
    core_audio_state_init(&s);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M01, false);
    CoreAudioCommit c1 = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_PLAY, c1.action);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M01, false);
    CoreAudioCommit c2 = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_NONE, c2.action);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M01, true);
    CoreAudioCommit c3 = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_PLAY, c3.action);
}

static void test_new_track_starts_muted_when_user_muted(void)
{
    CoreAudioState s;
    core_audio_state_init(&s);

    core_audio_set_user_muted(&s, true);
    core_audio_request_play(&s, CORE_AUDIO_TRACK_M01, false);

    CoreAudioCommit c1 = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_PLAY, c1.action);
    TEST_ASSERT_TRUE(c1.effective_muted);
    TEST_ASSERT_TRUE(c1.mute_changed);

    core_audio_request_play(&s, CORE_AUDIO_TRACK_M02, false);
    CoreAudioCommit c2 = core_audio_commit_frame(&s);
    TEST_ASSERT_EQUAL_INT(CORE_AUDIO_COMMIT_PLAY, c2.action);
    TEST_ASSERT_EQUAL_UINT8(CORE_AUDIO_TRACK_M02, c2.track_id);
    TEST_ASSERT_TRUE(c2.effective_muted);
}

static void test_pause_mute_does_not_clobber_user_mute(void)
{
    CoreAudioState s;
    core_audio_state_init(&s);

    core_audio_set_user_muted(&s, true);
    core_audio_set_pause_muted(&s, true);
    CoreAudioCommit c1 = core_audio_commit_frame(&s);
    TEST_ASSERT_TRUE(c1.effective_muted);

    core_audio_set_pause_muted(&s, false);
    CoreAudioCommit c2 = core_audio_commit_frame(&s);
    TEST_ASSERT_TRUE(c2.effective_muted);

    core_audio_set_user_muted(&s, false);
    CoreAudioCommit c3 = core_audio_commit_frame(&s);
    TEST_ASSERT_FALSE(c3.effective_muted);
    TEST_ASSERT_TRUE(c3.mute_changed);
}

static void test_loop_counter_saturates_at_999(void)
{
    uint16_t count = 0u;
    for (uint16_t i = 0u; i < 1050u; i++)
    {
        count = core_audio_inc_loop_counter(count);
    }
    TEST_ASSERT_EQUAL_UINT16(999u, count);
    TEST_ASSERT_EQUAL_UINT16(999u, core_audio_inc_loop_counter(999u));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_init_defaults);
    RUN_TEST(test_last_request_in_frame_wins);
    RUN_TEST(test_stop_overrides_earlier_play_in_same_frame);
    RUN_TEST(test_same_track_no_restart_does_not_retrigger);
    RUN_TEST(test_new_track_starts_muted_when_user_muted);
    RUN_TEST(test_pause_mute_does_not_clobber_user_mute);
    RUN_TEST(test_loop_counter_saturates_at_999);
    return UNITY_END();
}
