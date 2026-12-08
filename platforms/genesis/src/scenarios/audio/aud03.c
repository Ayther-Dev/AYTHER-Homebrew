#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static void aud03_open(u32 seed)
{
    (void)seed;
    ui_text_draw_ascii(BG_A, "AUD-03 SWITCH TRACK", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD03, 2u, 4u, PAL0);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud03_step(const CoreInputState *input, u32 game_frame)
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
        audio_service_stop_bgm();
    }
}

static void aud03_draw(void)
{
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud03_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud03_auto_seq[] = {
    {0u, 0u},
    {10u, CORE_BTN_B},
    {13u, 0u},
};

const ScenarioDesc scn_aud03 = {
    "AUD-03",
    14u,
    TXT_LIST_AUD03,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud03_auto_seq,
    (u16)(sizeof(aud03_auto_seq) / sizeof(aud03_auto_seq[0])),
    30u,
    aud03_open,
    aud03_step,
    aud03_draw,
    aud03_close,
};
