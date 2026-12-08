#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static void aud04_open(u32 seed)
{
    (void)seed;
    ui_text_draw_ascii(BG_A, "AUD-04 STOP / MUTE", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD04, 2u, 4u, PAL0);
    audio_service_set_user_muted(0u);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud04_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 0u);
    }
    else if ((input->pressed & CORE_BTN_B) != 0u)
    {
        audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M02, 0u);
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        u8 next_mute = audio_service_is_user_muted() != 0u ? 0u : 1u;
        audio_service_set_user_muted(next_mute);
    }
    else if ((input->pressed & CORE_BTN_UP) != 0u)
    {
        audio_service_stop_bgm();
    }
}

static void aud04_draw(void)
{
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud04_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud04_auto_seq[] = {
    {0u, 0u},  {8u, CORE_BTN_C},  {11u, 0u}, {16u, CORE_BTN_B},
    {19u, 0u}, {24u, CORE_BTN_C}, {27u, 0u},
};

const ScenarioDesc scn_aud04 = {
    "AUD-04",
    15u,
    TXT_LIST_AUD04,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud04_auto_seq,
    (u16)(sizeof(aud04_auto_seq) / sizeof(aud04_auto_seq[0])),
    36u,
    aud04_open,
    aud04_step,
    aud04_draw,
    aud04_close,
};
