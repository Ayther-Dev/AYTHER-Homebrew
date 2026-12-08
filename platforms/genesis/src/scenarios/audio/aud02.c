#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static void aud02_open(u32 seed)
{
    (void)seed;
    ui_text_draw_ascii(BG_A, "AUD-02 MUSIC M-02", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD02, 2u, 4u, PAL0);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M02, 1u);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud02_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M02, 1u);
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        audio_service_stop_bgm();
    }
}

static void aud02_draw(void)
{
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud02_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud02_auto_seq[] = {
    {0u, 0u},
    {30u, CORE_BTN_C},
    {33u, 0u},
};

const ScenarioDesc scn_aud02 = {
    "AUD-02",
    13u,
    TXT_LIST_AUD02,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud02_auto_seq,
    (u16)(sizeof(aud02_auto_seq) / sizeof(aud02_auto_seq[0])),
    45u,
    aud02_open,
    aud02_step,
    aud02_draw,
    aud02_close,
};
