#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static u8 aud09_last_sfx = 0u;

static void aud09_open(u32 seed)
{
    (void)seed;
    aud09_last_sfx = 0u;
    ui_text_draw_ascii(BG_A, "AUD-09 OVERLAP M+S", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD09, 2u, 4u, PAL0);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
    ui_text_draw_ascii(BG_A, "SFX: ----  ", 2u, 8u, PAL0);
}

static void aud09_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_01);
        aud09_last_sfx = 1u;
    }
    else if ((input->pressed & CORE_BTN_B) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_03);
        aud09_last_sfx = 3u;
    }
    else if ((input->pressed & CORE_BTN_C) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_05);
        aud09_last_sfx = 5u;
    }
}

static void aud09_draw(void)
{
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
    if (aud09_last_sfx == 1u)
    {
        ui_text_draw_ascii(BG_A, "SFX: SFX-01", 2u, 8u, PAL0);
    }
    else if (aud09_last_sfx == 3u)
    {
        ui_text_draw_ascii(BG_A, "SFX: SFX-03", 2u, 8u, PAL0);
    }
    else if (aud09_last_sfx == 5u)
    {
        ui_text_draw_ascii(BG_A, "SFX: SFX-05", 2u, 8u, PAL0);
    }
}

static void aud09_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud09_auto_seq[] = {
    {0u, 0u},  {8u, CORE_BTN_A},  {11u, 0u}, {18u, CORE_BTN_B},
    {21u, 0u}, {28u, CORE_BTN_C}, {31u, 0u},
};

const ScenarioDesc scn_aud09 = {
    "AUD-09",
    20u,
    TXT_LIST_AUD09,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud09_auto_seq,
    (u16)(sizeof(aud09_auto_seq) / sizeof(aud09_auto_seq[0])),
    40u,
    aud09_open,
    aud09_step,
    aud09_draw,
    aud09_close,
};
