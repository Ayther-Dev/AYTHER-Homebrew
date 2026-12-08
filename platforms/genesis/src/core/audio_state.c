#include "audio_state.h"

void core_audio_state_init(CoreAudioState *s)
{
    if (!s)
    {
        return;
    }

    s->playing = false;
    s->active_track = (uint8_t)CORE_AUDIO_TRACK_NONE;
    s->user_muted = false;
    s->pause_muted = false;
    s->last_effective_muted = false;
    s->pending_req = (uint8_t)CORE_AUDIO_REQ_NONE;
    s->pending_track = (uint8_t)CORE_AUDIO_TRACK_NONE;
    s->pending_restart = false;
}

void core_audio_request_play(CoreAudioState *s, uint8_t track_id, bool restart)
{
    if (!s)
    {
        return;
    }

    if (track_id == (uint8_t)CORE_AUDIO_TRACK_NONE)
    {
        core_audio_request_stop(s);
        return;
    }

    s->pending_req = (uint8_t)CORE_AUDIO_REQ_PLAY;
    s->pending_track = track_id;
    s->pending_restart = restart;
}

void core_audio_request_stop(CoreAudioState *s)
{
    if (!s)
    {
        return;
    }

    s->pending_req = (uint8_t)CORE_AUDIO_REQ_STOP;
    s->pending_track = (uint8_t)CORE_AUDIO_TRACK_NONE;
    s->pending_restart = false;
}

void core_audio_set_user_muted(CoreAudioState *s, bool muted)
{
    if (!s)
    {
        return;
    }

    s->user_muted = muted;
}

void core_audio_set_pause_muted(CoreAudioState *s, bool muted)
{
    if (!s)
    {
        return;
    }

    s->pause_muted = muted;
}

bool core_audio_is_effective_muted(const CoreAudioState *s)
{
    if (!s)
    {
        return false;
    }

    return s->user_muted || s->pause_muted;
}

CoreAudioCommit core_audio_commit_frame(CoreAudioState *s)
{
    CoreAudioCommit out = {CORE_AUDIO_COMMIT_NONE, (uint8_t)CORE_AUDIO_TRACK_NONE, false, false};

    if (!s)
    {
        return out;
    }

    if (s->pending_req == (uint8_t)CORE_AUDIO_REQ_PLAY)
    {
        if (!s->playing || s->active_track != s->pending_track || s->pending_restart)
        {
            s->playing = true;
            s->active_track = s->pending_track;
            out.action = CORE_AUDIO_COMMIT_PLAY;
            out.track_id = s->active_track;
        }
    }
    else if (s->pending_req == (uint8_t)CORE_AUDIO_REQ_STOP)
    {
        if (s->playing || s->active_track != (uint8_t)CORE_AUDIO_TRACK_NONE)
        {
            s->playing = false;
            s->active_track = (uint8_t)CORE_AUDIO_TRACK_NONE;
            out.action = CORE_AUDIO_COMMIT_STOP;
        }
    }

    s->pending_req = (uint8_t)CORE_AUDIO_REQ_NONE;
    s->pending_track = (uint8_t)CORE_AUDIO_TRACK_NONE;
    s->pending_restart = false;

    out.effective_muted = core_audio_is_effective_muted(s);
    out.mute_changed = (out.effective_muted != s->last_effective_muted);
    s->last_effective_muted = out.effective_muted;

    return out;
}

uint16_t core_audio_inc_loop_counter(uint16_t current)
{
    if (current >= 999u)
    {
        return 999u;
    }
    return (uint16_t)(current + 1u);
}
