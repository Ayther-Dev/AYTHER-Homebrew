#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/input.h"
#include "../../core/prng.h"
#include "../../core/public_vars.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"

#define SYS06_STEPS 16u

static u32 sys06_seed = 0x00C0FFEEu;
static u32 sys06_crc = 0u;
static u8 sys06_step_idx = 0u;
static u8 sys06_running = 0u;
static u32 sys06_rng = 0u;

static void fmt_hex32(char *buf, u32 v)
{
    static const char hex[] = "0123456789ABCDEF";
    for (u8 i = 0u; i < 8u; i++)
    {
        buf[7u - i] = hex[v & 0x0Fu];
        v >>= 4u;
    }
    buf[8] = '\0';
}

static void start_run(void)
{
    rng_seed = sys06_seed;
    player_x = 0;
    player_y = 0;
    score = 0u;
    moves_done = 0u;
    core_prng_seed(&sys06_rng, sys06_seed);
    sys06_step_idx = 0u;
    sys06_running = 1u;
    sys06_crc = 0u;
}

static void sys06_open(u32 seed)
{
    sys06_seed = seed;
    sys06_crc = 0u;
    sys06_step_idx = 0u;
    sys06_running = 0u;
    ui_text_draw_ascii(BG_A, "SYS-06 DETERMINISM", 2u, 2u, PAL0);
    ui_text_draw_ascii(BG_A, "A:RUN  B:ALT SEED  L/R:ADJ", 2u, 4u, PAL0);
}

static void sys06_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_B) != 0u)
    {
        sys06_seed = (sys06_seed == 0x00C0FFEEu) ? 0x12345678u : 0x00C0FFEEu;
    }
    else if ((input->pressed & CORE_BTN_RIGHT) != 0u)
    {
        sys06_seed = (u32)(sys06_seed + 1u);
    }
    else if ((input->pressed & CORE_BTN_LEFT) != 0u)
    {
        sys06_seed = (u32)(sys06_seed - 1u);
    }
    else if ((input->pressed & CORE_BTN_A) != 0u)
    {
        start_run();
    }

    if (sys06_running != 0u)
    {
        if (sys06_step_idx < SYS06_STEPS)
        {
            u32 r = core_prng_next(&sys06_rng);
            player_x = (s16)((r & 0xFFu));
            player_y = (s16)(((r >> 8u) & 0x7Fu));
            score = (u32)(score + (r & 0x3Fu));
            moves_done = (u8)(moves_done + 1u);
            sys06_step_idx++;
        }
        if (sys06_step_idx >= SYS06_STEPS)
        {
            CorePublicRam snap;
            sys06_running = 0u;
            public_ram_to_core(&snap);
            sys06_crc = core_public_vars_crc32(&snap);
        }
    }
}

static void sys06_draw(void)
{
    char buf[9];

    fmt_hex32(buf, sys06_seed);
    ui_text_draw_ascii(BG_A, "SEED :", 2u, 7u, PAL0);
    ui_text_draw_ascii(BG_A, buf, 9u, 7u, PAL0);

    fmt_hex32(buf, sys06_crc);
    ui_text_draw_ascii(BG_A, "CRC32:", 2u, 9u, PAL0);
    ui_text_draw_ascii(BG_A, buf, 9u, 9u, PAL0);

    ui_text_draw_ascii(BG_A, sys06_running ? "STATE: RUNNING" : "STATE: READY  ", 2u, 11u, PAL0);
}

static void sys06_close(void) {}

static const AutoSeqSegment sys06_auto_seq[] = {
    {0u, CORE_BTN_A}, {3u, 0u}, {24u, CORE_BTN_B}, {27u, 0u}, {30u, CORE_BTN_A}, {33u, 0u},
};

const ScenarioDesc scn_sys06 = {
    "SYS-06",
    26u,
    TXT_LIST_SYS06,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys06_auto_seq,
    (u16)(sizeof(sys06_auto_seq) / sizeof(sys06_auto_seq[0])),
    55u,
    sys06_open,
    sys06_step,
    sys06_draw,
    sys06_close,
};
