#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static u8 aud08_state = 0u;

static void aud08_open(u32 seed)
{
    (void)seed;
    aud08_state = 0u;
    ui_text_draw_ascii(BG_A, "AUD-08 PCM SAMPLE", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD08, 2u, 4u, PAL0);
    ui_text_draw_ascii(BG_A, "PCM: IDLE   ", 2u, 6u, PAL0);
}

static void aud08_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_05);
        aud08_state = 1u;
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        audio_service_stop_sfx();
        aud08_state = 2u;
    }
}

static void aud08_draw(void)
{
    if (aud08_state == 1u)
    {
        ui_text_draw_ascii(BG_A, "PCM: SFX-05 ", 2u, 6u, PAL0);
    }
    else if (aud08_state == 2u)
    {
        ui_text_draw_ascii(BG_A, "PCM: STOPPED", 2u, 6u, PAL0);
    }
}

static void aud08_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud08_auto_seq[] = {
    {0u, CORE_BTN_A},
    {3u, 0u},
    {20u, CORE_BTN_C},
    {23u, 0u},
};

const ScenarioDesc scn_aud08 = {
    "AUD-08",
    19u,
    TXT_LIST_AUD08,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud08_auto_seq,
    (u16)(sizeof(aud08_auto_seq) / sizeof(aud08_auto_seq[0])),
    30u,
    aud08_open,
    aud08_step,
    aud08_draw,
    aud08_close,
};
