#ifndef AYTHER_PLATFORM_H
#define AYTHER_PLATFORM_H

#include <types.h>

typedef struct
{
    u32 frame;
    u16 mask;
} AutoSeqSegment;

/* Initialize VBlank interrupt, 3-button pad on port 1, and PAL detection. */
void platform_init(void);

/* Read port 1 as a 3-button pad mapped to CORE_BTN_* bits (0 if absent/unknown). */
u16 platform_read_pad1(void);

/* Wait for next VBlank and accumulate any missed VBlanks into lag_frames. */
void platform_wait_vblank(u8 count_lag);

/* Resync VBlank baseline after blocking screen transitions. */
void platform_resync_vblank(void);

/* Return the button mask for a given auto-sequence frame. */
u16 platform_auto_seq_mask(const AutoSeqSegment *segs, u16 count, u32 frame);

#endif
