#ifndef AYTHER_UI_TEXT_H
#define AYTHER_UI_TEXT_H

#include <genesis.h>
#include "../app/text_table.h"

#define UI_FONT_TILE_BASE 16u

/* Load the 8x8 custom font into fixed VRAM tile slots. */
void ui_text_load_font(void);

/* Draw a localized text entry using the active public RAM language. */
void ui_text_draw(VDPPlane plane, TextId id, u16 x, u16 y, u16 pal);

/* Draw a plain ASCII string (versions, build IDs, scenario IDs). */
void ui_text_draw_ascii(VDPPlane plane, const char *str, u16 x, u16 y, u16 pal);

/* Clear all tiles on a VDP plane. */
void ui_text_clear_plane(VDPPlane plane);

#endif
