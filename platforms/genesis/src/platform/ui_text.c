#include "ui_text.h"

#include "font_data.h"
#include "../public_ram/public_ram.h"

void ui_text_load_font(void)
{
    VDP_loadTileData(ayther_font_tiles, UI_FONT_TILE_BASE, FONT_GLYPH_COUNT, DMA);
}

void ui_text_draw(VDPPlane plane, TextId id, u16 x, u16 y, u16 pal)
{
    const u8 *glyphs = text_get(id, language);
    u16 col = x;

    while (*glyphs != TEXT_END_MARKER)
    {
        u16 tile = (u16)(UI_FONT_TILE_BASE + *glyphs);
        VDP_setTileMapXY(plane, TILE_ATTR_FULL(pal, 1, 0, 0, tile), col, y);
        col++;
        glyphs++;
    }
}

void ui_text_draw_ascii(VDPPlane plane, const char *str, u16 x, u16 y, u16 pal)
{
    u16 col = x;

    while (*str != '\0')
    {
        unsigned char c = (unsigned char)*str;
        u16 glyph = (c >= 0x20u && c <= 0x7Eu) ? (u16)(c - 0x20u) : 0u;
        u16 tile = (u16)(UI_FONT_TILE_BASE + glyph);
        VDP_setTileMapXY(plane, TILE_ATTR_FULL(pal, 1, 0, 0, tile), col, y);
        col++;
        str++;
    }
}

void ui_text_clear_plane(VDPPlane plane)
{
    VDP_clearPlane(plane, TRUE);
}
