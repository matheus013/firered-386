#ifndef GUARD_KEYBOARD_BUTTON_LABELS_H
#define GUARD_KEYBOARD_BUTTON_LABELS_H

#include "game_settings.h"

// The original button lettering is baked into 4bpp OBJ tiles. Replace only the
// label area after the sheet is loaded, before the first sprite is displayed.
// VRAM supports halfword writes, with four pixels per halfword.
static void DrawTileLabel(volatile u16 *base, u8 tilesPerRow, u8 x, u8 y, u8 width, u8 height,
                              u8 ink, u8 paper, const char *label)
{
    static const u8 letters[26][5] =
    {
        ['A'-'A'] = {2,5,7,5,5}, ['B'-'A'] = {6,5,6,5,6},
        ['C'-'A'] = {3,4,4,4,3}, ['D'-'A'] = {6,5,5,5,6},
        ['E'-'A'] = {7,4,6,4,7}, ['G'-'A'] = {3,4,5,5,3},
        ['H'-'A'] = {5,5,7,5,5},
        ['I'-'A'] = {7,2,2,2,7}, ['L'-'A'] = {4,4,4,4,7},
        ['M'-'A'] = {5,7,7,5,5}, ['N'-'A'] = {5,7,7,7,5},
        ['O'-'A'] = {2,5,5,5,2}, ['P'-'A'] = {6,5,6,4,4},
        ['R'-'A'] = {6,5,6,5,5}, ['S'-'A'] = {3,4,2,1,6},
        ['T'-'A'] = {7,2,2,2,2}, ['U'-'A'] = {5,5,5,5,7},
        ['V'-'A'] = {5,5,5,5,2},
    };
    u32 length = 0;
    s32 left, top, dx, dy;
    while (label[length])
        length++;
    if (length * 4 > width + 1 || height < 5) return;
    left = (width + 1 - length * 4) / 2;
    top = (height - 5) / 2;
    for (dy = 0; dy < height; dy++)
    {
        for (dx = 0; dx < width; dx++)
        {
            u32 px = x + dx, py = y + dy;
            u32 shift = (px & 3) * 4;
            u32 index = ((py / 8) * tilesPerRow + px / 8) * 16 + (py & 7) * 2 + (px & 7) / 4;
            u32 col = dx - left, row = dy - top;
            u16 color = paper;
            if (row < 5 && col / 4 < length && col % 4 < 3
                && (letters[label[col / 4] - 'A'][row] & (4 >> (col % 4))))
                color = ink;
            base[index] = (base[index] & ~(15 << shift)) | (color << shift);
        }
    }
}

static inline void DrawKeyboardLabel(u16 tag, u8 tilesPerRow, u8 x, u8 y, u8 width, u8 height,
                                     u8 ink, u8 paper, const char *label)
{
    u16 tile = GetSpriteTileStartByTag(tag);
    if (tile != TAG_NONE)
        DrawTileLabel((volatile u16 *)OBJ_VRAM0 + tile * 16, tilesPerRow,
                      x, y, width, height, ink, paper, label);
}

#endif
