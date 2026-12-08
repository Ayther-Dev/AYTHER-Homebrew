#ifndef AYTHER_PLATFORM_AUDIO_SERVICE_H
#define AYTHER_PLATFORM_AUDIO_SERVICE_H

#include <genesis.h>

#include "../core/audio_state.h"

typedef enum
{
    AUDIO_SFX_01 = 0,
    AUDIO_SFX_02 = 1,
    AUDIO_SFX_03 = 2,
    AUDIO_SFX_04 = 3,
    AUDIO_SFX_05 = 4
} AudioSfxId;

/* Initialize Echo Z80 driver and register the 5 instruments (FM0, FM1, PSG0, PSG1, PCM0). */
void audio_service_init(void);

/* Queue BGM play/switch for this frame (last request wins at commit). */
void audio_service_play_bgm(uint8_t track_id, u8 restart);

/* Queue BGM stop for this frame (last request wins at commit). */
void audio_service_stop_bgm(void);

/* Set or clear user mute (persists across track switches). */
void audio_service_set_user_muted(u8 muted);

/* Set or clear pause mute (does not alter user mute). */
void audio_service_set_pause_muted(u8 muted);

/* Query current BGM / mute state. */
u8 audio_service_is_playing(void);
u8 audio_service_is_user_muted(void);
u8 audio_service_is_effective_muted(void);
uint8_t audio_service_active_track(void);

/* Play or cut an Echo SFX stream with channel lock. */
void audio_service_play_sfx(AudioSfxId sfx_id);
void audio_service_stop_sfx(void);

/* Immediately stop all BGM and SFX and clear pending BGM state (for scenario exit). */
void audio_service_stop_all(void);

/* Commit the frame's queued BGM and mute state to Echo (call once per frame). */
void audio_service_commit_frame(void);

/* Draw localized common audio status line (playing/stopped/muted + track name). */
void audio_service_draw_status(VDPPlane plane, u16 x, u16 y, u16 pal);

#endif
