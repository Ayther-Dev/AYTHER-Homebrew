#include "../scenario.h"

#include <genesis.h>

#include "../../app/text_table.h"
#include "../../core/input.h"
#include "../../platform/ui_text.h"
#include "../../public_ram/public_ram.h"

#define SYS02_VAR_COUNT 18u

typedef struct
{
    const char *name;
    u8 is_rw;
} Sys02VarMeta;

static const Sys02VarMeta k_vars[SYS02_VAR_COUNT] = {
    {"01 game_state   ", 0u}, {"02 scenario_id  ", 0u}, {"03 player_x     ", 1u},
    {"04 player_y     ", 1u}, {"05 player_health", 1u}, {"06 player_action", 1u},
    {"07 player_dir   ", 1u}, {"08 anim_frame   ", 1u}, {"09 enemy_count  ", 1u},
    {"10 score        ", 1u}, {"11 rng_seed     ", 1u}, {"12 frame_counter", 0u},
    {"13 game_frames  ", 0u}, {"14 lag_frames   ", 0u}, {"15 moves_done   ", 1u},
    {"16 sprite_ctx   ", 1u}, {"17 video_pal    ", 0u}, {"18 language     ", 0u},
};

static u8 sys02_cursor = 0u;

static void fmt_dec_u32(char *buf, u32 v)
{
    char tmp[11];
    u8 n = 0u;
    if (v == 0u)
    {
        buf[0] = '0';
        buf[1] = '\0';
        return;
    }
    while (v > 0u && n < 10u)
    {
        tmp[n++] = (char)('0' + (v % 10u));
        v /= 10u;
    }
    for (u8 i = 0u; i < n; i++)
    {
        buf[i] = tmp[n - 1u - i];
    }
    buf[n] = '\0';
}

static void fmt_dec_s16(char *buf, s16 v)
{
    if (v < 0)
    {
        buf[0] = '-';
        fmt_dec_u32(&buf[1], (u32)(-v));
    }
    else
    {
        fmt_dec_u32(buf, (u32)v);
    }
}

static void read_var_str(u8 idx, char *buf)
{
    switch (idx)
    {
    case 0u:
        fmt_dec_u32(buf, game_state);
        break;
    case 1u:
        fmt_dec_u32(buf, scenario_id);
        break;
    case 2u:
        fmt_dec_s16(buf, player_x);
        break;
    case 3u:
        fmt_dec_s16(buf, player_y);
        break;
    case 4u:
        fmt_dec_u32(buf, player_health);
        break;
    case 5u:
        fmt_dec_u32(buf, player_action);
        break;
    case 6u:
        fmt_dec_u32(buf, player_direction);
        break;
    case 7u:
        fmt_dec_u32(buf, animation_frame);
        break;
    case 8u:
        fmt_dec_u32(buf, enemy_count);
        break;
    case 9u:
        fmt_dec_u32(buf, score);
        break;
    case 10u:
        fmt_dec_u32(buf, rng_seed);
        break;
    case 11u:
        fmt_dec_u32(buf, frame_counter);
        break;
    case 12u:
        fmt_dec_u32(buf, game_frames);
        break;
    case 13u:
        fmt_dec_u32(buf, lag_frames);
        break;
    case 14u:
        fmt_dec_u32(buf, moves_done);
        break;
    case 15u:
        fmt_dec_u32(buf, sprite_context);
        break;
    case 16u:
        fmt_dec_u32(buf, video_pal);
        break;
    case 17u:
        fmt_dec_u32(buf, language);
        break;
    default:
        buf[0] = '0';
        buf[1] = '\0';
        break;
    }
}

static void adjust_rw_var(u8 idx, s8 delta)
{
    if (k_vars[idx].is_rw == 0u)
    {
        return;
    }

    switch (idx)
    {
    case 2u:
        player_x = (s16)(player_x + delta);
        break;
    case 3u:
        player_y = (s16)(player_y + delta);
        break;
    case 4u:
        if (delta > 0 && player_health < CORE_PLAYER_HEALTH_MAX)
        {
            player_health = (u8)(player_health + 1u);
        }
        else if (delta < 0 && player_health > 0u)
        {
            player_health = (u8)(player_health - 1u);
        }
        break;
    case 5u:
        if (delta > 0 && player_action < 6u)
        {
            player_action = (u8)(player_action + 1u);
        }
        else if (delta < 0 && player_action > 0u)
        {
            player_action = (u8)(player_action - 1u);
        }
        break;
    case 6u:
        player_direction = (player_direction == 0u) ? 1u : 0u;
        break;
    case 7u:
        animation_frame = (u8)(animation_frame + delta);
        break;
    case 8u:
        if (delta > 0 && enemy_count < 8u)
        {
            enemy_count = (u8)(enemy_count + 1u);
        }
        else if (delta < 0 && enemy_count > 0u)
        {
            enemy_count = (u8)(enemy_count - 1u);
        }
        break;
    case 9u:
        if (delta > 0)
        {
            score = (u32)(score + 10u);
        }
        else if (score >= 10u)
        {
            score = (u32)(score - 10u);
        }
        break;
    case 10u:
        rng_seed = (u32)(rng_seed + (u32)delta);
        break;
    case 14u:
        moves_done = (u8)(moves_done + delta);
        break;
    case 15u:
        sprite_context = (sprite_context == 0u) ? 1u : 0u;
        break;
    default:
        break;
    }
}

static void sys02_open(u32 seed)
{
    (void)seed;
    sys02_cursor = 0u;
    ui_text_draw_ascii(BG_A, "SYS-02 MEMORY TEST (18 VARS)", 2u, 1u, PAL0);
}

static void sys02_step(const CoreInputState *input, u32 game_frame)
{
    (void)game_frame;
    if ((input->pressed & CORE_BTN_UP) != 0u)
    {
        sys02_cursor = (sys02_cursor == 0u) ? (SYS02_VAR_COUNT - 1u) : (u8)(sys02_cursor - 1u);
    }
    else if ((input->pressed & CORE_BTN_DOWN) != 0u)
    {
        sys02_cursor = (u8)((sys02_cursor + 1u) % SYS02_VAR_COUNT);
    }
    else if ((input->pressed & (CORE_BTN_RIGHT | CORE_BTN_A)) != 0u)
    {
        adjust_rw_var(sys02_cursor, 1);
    }
    else if ((input->pressed & CORE_BTN_LEFT) != 0u)
    {
        adjust_rw_var(sys02_cursor, -1);
    }
}

static void sys02_draw(void)
{
    char val[12];
    for (u8 i = 0u; i < SYS02_VAR_COUNT; i++)
    {
        u16 row = (u16)(3u + i);
        ui_text_draw_ascii(BG_A, (i == sys02_cursor) ? ">" : " ", 1u, row, PAL0);
        ui_text_draw_ascii(BG_A, k_vars[i].name, 2u, row, PAL0);
        ui_text_draw_ascii(BG_A, k_vars[i].is_rw ? "RW" : "RO", 19u, row, PAL0);
        read_var_str(i, val);
        ui_text_draw_ascii(BG_A, "            ", 22u, row, PAL0);
        ui_text_draw_ascii(BG_A, val, 22u, row, PAL0);
    }
}

static void sys02_close(void) {}

static const AutoSeqSegment sys02_auto_seq[] = {
    {0u, 0u},  {2u, CORE_BTN_DOWN},   {4u, 0u},  {6u, CORE_BTN_DOWN},
    {8u, 0u},  {10u, CORE_BTN_DOWN},  {12u, 0u}, {14u, CORE_BTN_DOWN},
    {16u, 0u}, {18u, CORE_BTN_RIGHT}, {20u, 0u}, {22u, CORE_BTN_RIGHT},
    {24u, 0u},
};

const ScenarioDesc scn_sys02 = {
    "SYS-02",
    22u,
    TXT_LIST_SYS02,
    SCN_SEC_SYSTEM,
    1u,
    0u,
    0x00C0FFEEu,
    sys02_auto_seq,
    (u16)(sizeof(sys02_auto_seq) / sizeof(sys02_auto_seq[0])),
    30u,
    sys02_open,
    sys02_step,
    sys02_draw,
    sys02_close,
};
