#include "../scenario.h"

#include <genesis.h>

#include "../../core/input.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

static u8 aud05_last_sfx = 0u;

static void aud05_open(u32 seed)
{
    (void)seed;
    aud05_last_sfx = 0u;
    ui_text_draw_ascii(BG_A, "AUD-05 PSG SFX", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD05, 2u, 4u, PAL0);
    ui_text_draw_ascii(BG_A, "LAST: ----", 2u, 6u, PAL0);
}

static void aud05_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_A) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_01);
        aud05_last_sfx = 1u;
    }
    else if ((input->pressed & CORE_BTN_B) != 0u)
    {
        audio_service_play_sfx(AUDIO_SFX_02);
        aud05_last_sfx = 2u;
    }
}

static void aud05_draw(void)
{
    if (aud05_last_sfx == 1u)
    {
        ui_text_draw_ascii(BG_A, "LAST: SFX-01", 2u, 6u, PAL0);
    }
    else if (aud05_last_sfx == 2u)
    {
        ui_text_draw_ascii(BG_A, "LAST: SFX-02", 2u, 6u, PAL0);
    }
}

static void aud05_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud05_auto_seq[] = {
    {0u, CORE_BTN_A},
    {3u, 0u},
    {14u, CORE_BTN_B},
    {17u, 0u},
};

const ScenarioDesc scn_aud05 = {
    "AUD-05",
    16u,
    TXT_LIST_AUD05,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud05_auto_seq,
    (u16)(sizeof(aud05_auto_seq) / sizeof(aud05_auto_seq[0])),
    30u,
    aud05_open,
    aud05_step,
    aud05_draw,
    aud05_close,
};
