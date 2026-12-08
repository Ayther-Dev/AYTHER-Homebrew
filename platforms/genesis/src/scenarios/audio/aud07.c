#include "../scenario.h"

#include <genesis.h>

#include "../../core/audio_state.h"
#include "../../platform/audio_service.h"
#include "../../platform/ui_text.h"
#include "../../app/text_table.h"

#define M01_INTRO_TICKS 48u
#define M01_LOOP_TICKS 96u

static u16 aud07_loops = 0u;
static u32 aud07_ticks = 0u;

static void aud07_open(u32 seed)
{
    (void)seed;
    aud07_loops = 0u;
    aud07_ticks = 0u;
    ui_text_draw_ascii(BG_A, "AUD-07 LOOP COUNTER", 2u, 2u, PAL0);
    ui_text_draw(BG_A, TXT_AUD_HINT_AUD07, 2u, 4u, PAL0);
    audio_service_play_bgm((uint8_t)CORE_AUDIO_TRACK_M01, 1u);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud07_step(const CoreInputState *input, u32 game_frame)
{
    (void)input;
    (void)game_frame;
    aud07_ticks = (u32)(aud07_ticks + 1u);
    if (aud07_ticks >= (u32)(M01_INTRO_TICKS + M01_LOOP_TICKS))
    {
        u32 rel = (u32)(aud07_ticks - (u32)(M01_INTRO_TICKS + M01_LOOP_TICKS));
        if ((rel % M01_LOOP_TICKS) == 0u)
        {
            aud07_loops = core_audio_inc_loop_counter(aud07_loops);
        }
    }
}

static void aud07_draw(void)
{
    char buf[4];
    u16 v = aud07_loops;

    buf[0] = (char)('0' + ((v / 100u) % 10u));
    buf[1] = (char)('0' + ((v / 10u) % 10u));
    buf[2] = (char)('0' + (v % 10u));
    buf[3] = '\0';

    ui_text_draw_ascii(BG_A, buf, 10u, 4u, PAL0);
    audio_service_draw_status(BG_A, 2u, 6u, PAL0);
}

static void aud07_close(void)
{
    audio_service_stop_all();
}

static const AutoSeqSegment aud07_auto_seq[] = {
    {0u, 0u},
};

const ScenarioDesc scn_aud07 = {
    "AUD-07",
    18u,
    TXT_LIST_AUD07,
    SCN_SEC_AUDIO,
    1u,
    0u,
    0x00C0FFEEu,
    aud07_auto_seq,
    (u16)(sizeof(aud07_auto_seq) / sizeof(aud07_auto_seq[0])),
    155u,
    aud07_open,
    aud07_step,
    aud07_draw,
    aud07_close,
};
