#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static u8 aud06_state = 0u;

static void aud06_open(u32 seed)
{
    (void)seed;
    aud06_state = 0u;
    ui_text_draw_ascii(BG_A, "AUD-06 FM SFX + CUT", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD06, 2u, 4u, PAL0);
    ui_text_draw_ascii(BG_A, "STATE: IDLE  ", 2u, 6u, PAL0);
}

static void aud06_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_03);
        aud06_state = 1u;
    }
    else if ((input->pressed & CORE_BTN_B) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_04);
        aud06_state = 2u;
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        audio_service_stop_sfx();
        aud06_state = 3u;
    }
}

static void aud06_draw(void)
{
    if (aud06_state == 1u)
    {
        ui_text_draw_ascii(BG_A, "STATE: SFX-03", 2u, 6u, PAL0);
    }
    else if (aud06_state == 2u)
    {
        ui_text_draw_ascii(BG_A, "STATE: SFX-04", 2u, 6u, PAL0);
    }
    else if (aud06_state == 3u)
    {
        ui_text_draw_ascii(BG_A, "STATE: CUT   ", 2u, 6u, PAL0);
    }
}

static void aud06_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud06_auto_seq[] = {
    {0u, CORE_BTN_A}, {3u, 0u}, {12u, CORE_BTN_B}, {15u, 0u}, {20u, CORE_BTN_C}, {23u, 0u},
};

const ScenarioDesc scn_aud06 = {
    "AUD-06",
    17u,
    TXT_LIST_AUD06,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud06_auto_seq,
    (u16)(sizeof(aud06_auto_seq) / sizeof(aud06_auto_seq[0])),
    32u,
    aud06_open,
    aud06_step,
    aud06_draw,
    aud06_close,
};
