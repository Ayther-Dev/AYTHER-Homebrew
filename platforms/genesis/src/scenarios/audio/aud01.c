#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static void aud01_open(u32 seed)
{
    (void)seed;
    ui_text_draw_ascii(BG_A, "AUD-01 MUSIC M-01", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD01, 2u, 4u, PAL0);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud01_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        audio_service_stop_bgm();
    }
}

static void aud01_draw(void)
{
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud01_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud01_auto_seq[] = {
    {0u, 0u},
    {30u, CORE_BTN_C},
    {33u, 0u},
};

const ScenarioDesc scn_aud01 = {
    "AUD-01",
    12u,
    TXT_LIST_AUD01,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud01_auto_seq,
    (u16)(sizeof(aud01_auto_seq) / sizeof(aud01_auto_seq[0])),
    45u,
    aud01_open,
    aud01_step,
    aud01_draw,
    aud01_close,
};
