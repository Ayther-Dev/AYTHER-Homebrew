#ifndef AYTHER_CORE_AUDIO_STATE_H
#define AYTHER_CORE_AUDIO_STATE_H

#include <stdbool.h>
#include <stdint.h>

typedef enum
{
    CORE_AUDIO_TRACK_NONE = 0,
    CORE_AUDIO_TRACK_M01 = 1,
    CORE_AUDIO_TRACK_M02 = 2
} CoreAudioTrack;

typedef enum
{
    CORE_AUDIO_REQ_NONE = 0,
    CORE_AUDIO_REQ_PLAY = 1,
    CORE_AUDIO_REQ_STOP = 2
} CoreAudioRequest;

typedef enum
{
    CORE_AUDIO_COMMIT_NONE = 0,
    CORE_AUDIO_COMMIT_PLAY = 1,
    CORE_AUDIO_COMMIT_STOP = 2
} CoreAudioCommitAction;

typedef struct
{
    CoreAudioCommitAction action;
    uint8_t track_id;
    bool effective_muted;
    bool mute_changed;
} CoreAudioCommit;

typedef struct
{
    bool playing;
    uint8_t active_track;
    bool user_muted;
    bool pause_muted;
    bool last_effective_muted;
    uint8_t pending_req;
    uint8_t pending_track;
    bool pending_restart;
} CoreAudioState;

/* Initialize audio state to stopped and unmuted with no pending request. */
void core_audio_state_init(CoreAudioState *s);

/* Queue a BGM play or restart request; the last request in a frame wins. */
void core_audio_request_play(CoreAudioState *s, uint8_t track_id, bool restart);

/* Queue a BGM stop request; overrides any earlier request in the same frame. */
void core_audio_request_stop(CoreAudioState *s);

/* Set or clear the user mute flag (persists across track switches). */
void core_audio_set_user_muted(CoreAudioState *s, bool muted);

/* Set or clear the pause-induced mute flag without altering user mute. */
void core_audio_set_pause_muted(CoreAudioState *s, bool muted);

/* Return true when either user mute or pause mute is active. */
bool core_audio_is_effective_muted(const CoreAudioState *s);

/* Commit any pending BGM request for this frame and report effective mute state. */
CoreAudioCommit core_audio_commit_frame(CoreAudioState *s);

/* Increment loop counter with saturation at 999 (AUD-07). */
uint16_t core_audio_inc_loop_counter(uint16_t current);

#endif
