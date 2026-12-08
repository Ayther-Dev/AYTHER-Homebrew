#ifndef AYTHER_HUD_H
#define AYTHER_HUD_H

#include <types.h>

/* Initialize shared HUD tiles and draw initial labels on BG_A. */
void hud_init(u32 initial_score, u8 initial_hp, u8 initial_moves);

/* Initialize shared HUD tiles and draw initial labels on a specific VDP plane. */
void hud_init_on(u16 plane, u32 initial_score, u8 initial_hp, u8 initial_moves);

/* Update only the score digits that changed (no VRAM fill/copy, CA-06.10.2). */
void hud_update_score(u32 new_score);

/* Update only the health bar segments that changed. */
void hud_update_health(u8 new_hp);

/* Update only the move completion icons that changed. */
void hud_update_moves(u8 new_moves);

#endif
