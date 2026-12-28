#ifndef FIRERED_PIXEL_HD_H
#define FIRERED_PIXEL_HD_H

#include <stdint.h>

// Round a diagonal only when adjacent neighbors agree and opposite edges
// differ. Keep half the original color at each corner to retain thin strokes.
static inline uint32_t HdCorner(uint32_t center, uint32_t a, uint32_t b)
{
    if (a != b || center == a)
        return center;
    return (center & a) + (((center ^ a) & 0xfefefefeu) >> 1);
}

static void HdFrame(const uint32_t *src, uint32_t *dst, int width, int height)
{
    for (int y = 0; y < height; ++y)
    {
        const uint32_t *row = src + y * width;
        const uint32_t *above = y ? row - width : row;
        const uint32_t *below = y + 1 < height ? row + width : row;
        uint32_t *out = dst + y * width * 4;
        for (int x = 0; x < width; ++x, out += 2)
        {
            uint32_t c = row[x], u = above[x], d = below[x];
            uint32_t l = x ? row[x - 1] : c;
            uint32_t r = x + 1 < width ? row[x + 1] : c;
            if (u != d && l != r)
            {
                out[0] = HdCorner(c, l, u);
                out[1] = HdCorner(c, u, r);
                out[2 * width] = HdCorner(c, l, d);
                out[2 * width + 1] = HdCorner(c, d, r);
            }
            else
                out[0] = out[1] = out[2 * width] = out[2 * width + 1] = c;
        }
    }
}
#endif
