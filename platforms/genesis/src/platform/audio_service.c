#include "audio_service.h"

#include "../../../../third_party/echo/c/echo.h"
#include "../app/text_table.h"
#include "resources.h"
#include "ui_text.h"

static CoreAudioState g_audio_state;

static const void *const k_echo_instruments[] = {inst_fm0_eif,  inst_fm1_eif,  inst_psg0_eef,
                                                 inst_psg1_eef, inst_pcm0_ewf, NULL};

static const void *track_ptr(uint8_t track_id)
{
    if (track_id == (uint8_t)CORE_AUDIO_TRACK_M02)
    {
        return m02_esf;
    }
    return m01_esf;
}

static const void *sfx_ptr(AudioSfxId sfx_id)
{
    switch (sfx_id)
    {
    case AUDIO_SFX_01:
        return sfx01_esf;
    case AUDIO_SFX_02:
        return sfx02_esf;
    case AUDIO_SFX_03:
        return sfx03_esf;
    case AUDIO_SFX_04:
        return sfx04_esf;
    case AUDIO_SFX_05:
        return sfx05_esf;
    default:
        return NULL;
    }
}

void audio_service_init(void)
{
    core_audio_state_init(&g_audio_state);
    echo_init(k_echo_instruments);
    echo_set_volume(0xFFu);
}

void audio_service_play_bgm(uint8_t track_id, u8 restart)
{
    core_audio_request_play(&g_audio_state, track_id, restart != 0u);
}

void audio_service_stop_bgm(void)
{
    core_audio_request_stop(&g_audio_state);
}

void audio_service_set_user_muted(u8 muted)
{
    core_audio_set_user_muted(&g_audio_state, muted != 0u);
}

void audio_service_set_pause_muted(u8 muted)
{
    core_audio_set_pause_muted(&g_audio_state, muted != 0u);
}

u8 audio_service_is_playing(void)
{
    return g_audio_state.playing ? 1u : 0u;
}

u8 audio_service_is_user_muted(void)
{
    return g_audio_state.user_muted ? 1u : 0u;
}

u8 audio_service_is_effective_muted(void)
{
    return core_audio_is_effective_muted(&g_audio_state) ? 1u : 0u;
}

uint8_t audio_service_active_track(void)
{
    return g_audio_state.active_track;
}

void audio_service_play_sfx(AudioSfxId sfx_id)
{
    const void *ptr = sfx_ptr(sfx_id);
    if (ptr != NULL)
    {
        echo_play_sfx(ptr);
    }
}

void audio_service_stop_sfx(void)
{
    echo_stop_sfx();
}

void audio_service_stop_all(void)
{
    echo_stop_bgm();
    echo_stop_sfx();
    core_audio_state_init(&g_audio_state);
    echo_set_volume(0xFFu);
}

void audio_service_commit_frame(void)
{
    CoreAudioCommit commit = core_audio_commit_frame(&g_audio_state);

    if (commit.action == CORE_AUDIO_COMMIT_PLAY)
    {
        echo_play_bgm(track_ptr(commit.track_id));
        echo_set_volume(commit.effective_muted ? 0x00u : 0xFFu);
    }
    else if (commit.action == CORE_AUDIO_COMMIT_STOP)
    {
        echo_stop_bgm();
        if (commit.mute_changed)
        {
            echo_set_volume(commit.effective_muted ? 0x00u : 0xFFu);
        }
    }
    else if (commit.mute_changed)
    {
        echo_set_volume(commit.effective_muted ? 0x00u : 0xFFu);
    }
}

void audio_service_draw_status(VDPPlane plane, u16 x, u16 y, u16 pal)
{
    TextId state_txt = TXT_AUD_STAT_STOPPED;
    TextId track_txt = TXT_AUD_TRACK_NONE;

    if (audio_service_is_effective_muted() != 0u)
    {
        state_txt = TXT_AUD_STAT_MUTED;
    }
    else if (audio_service_is_playing() != 0u)
    {
        state_txt = TXT_AUD_STAT_PLAYING;
    }

    if (g_audio_state.active_track == (uint8_t)CORE_AUDIO_TRACK_M01)
    {
        track_txt = TXT_AUD_TRACK_M01;
    }
    else if (g_audio_state.active_track == (uint8_t)CORE_AUDIO_TRACK_M02)
    {
        track_txt = TXT_AUD_TRACK_M02;
    }

    ui_text_draw(plane, state_txt, x, y, pal);
    ui_text_draw(plane, track_txt, (u16)(x + 9u), y, pal);
}
