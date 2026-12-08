#include "platform.h"

#include <genesis.h>

#include "../core/counters.h"
#include "../core/input.h"
#include "../public_ram/public_ram.h"

static volatile u32 vblank_ticks = 0;
static u32 last_sync_ticks = 0;

static void platform_vblank_cb(void)
{
    vblank_ticks = (u32)(vblank_ticks + 1u);
    frame_counter = (u32)(frame_counter + 1u);
}

void platform_init(void)
{
    u8 is_pal = IS_PAL_SYSTEM ? 1u : 0u;

    public_ram_init(is_pal);
    vblank_ticks = 0;
    last_sync_ticks = 0;

    JOY_setSupport(PORT_1, JOY_SUPPORT_3BTN);
    JOY_setSupport(PORT_2, JOY_SUPPORT_OFF);

    SYS_setVIntCallback(platform_vblank_cb);
}

u16 platform_read_pad1(void)
{
    u8 pad_type = JOY_getJoypadType(JOY_1);
    u16 raw;
    u16 mask = 0;

    if (pad_type != JOY_TYPE_PAD3 && pad_type != JOY_TYPE_PAD6)
    {
        return 0;
    }

    raw = JOY_readJoypad(JOY_1);
    if (raw & BUTTON_UP)
    {
        mask |= CORE_BTN_UP;
    }
    if (raw & BUTTON_DOWN)
    {
        mask |= CORE_BTN_DOWN;
    }
    if (raw & BUTTON_LEFT)
    {
        mask |= CORE_BTN_LEFT;
    }
    if (raw & BUTTON_RIGHT)
    {
        mask |= CORE_BTN_RIGHT;
    }
    if (raw & BUTTON_A)
    {
        mask |= CORE_BTN_A;
    }
    if (raw & BUTTON_B)
    {
        mask |= CORE_BTN_B;
    }
    if (raw & BUTTON_C)
    {
        mask |= CORE_BTN_C;
    }
    if (raw & BUTTON_START)
    {
        mask |= CORE_BTN_START;
    }

    return mask;
}

void platform_wait_vblank(u8 count_lag)
{
    u32 before = last_sync_ticks;
    u32 now;
    u32 delta;

    SYS_doVBlankProcess();
    now = vblank_ticks;
    delta = (u32)(now - before);
    last_sync_ticks = now;

    if (count_lag && delta > 1u)
    {
        u32 missed = delta - 1u;
        u32 sum = (u32)lag_frames + missed;
        lag_frames = (sum > 0xFFFFu) ? 0xFFFFu : (u16)sum;
    }
}

void platform_resync_vblank(void)
{
    last_sync_ticks = vblank_ticks;
}

u16 platform_auto_seq_mask(const AutoSeqSegment *segs, u16 count, u32 frame)
{
    u16 mask = 0;
    u16 i;

    for (i = 0; i < count; i++)
    {
        if (segs[i].frame <= frame)
        {
            mask = segs[i].mask;
        }
        else
        {
            break;
        }
    }

    return mask;
}
