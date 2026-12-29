#ifndef FIRERED_PIXEL_HD_H
#define FIRERED_PIXEL_HD_H

#include <stdint.h>

// Keep the whole playfield visible even in narrow windows. The decorative
// border normally occupies 1/9 of the output height.
static inline void FitGameViewport(int width, int height, int frameWidth, int frameHeight,
                                   int integerScale, int *gameWidth, int *gameHeight)
{
    if (width <= 0 || height <= 0)
    {
        *gameWidth = *gameHeight = 0;
        return;
    }
    if (integerScale && width >= frameWidth && height >= frameHeight)
    {
        int scale = width / frameWidth;
        if (scale > height / frameHeight)
            scale = height / frameHeight;
        *gameWidth = frameWidth * scale;
        *gameHeight = frameHeight * scale;
        return;
    }
    int h = integerScale ? height : height * 8 / 9;
    int w = h * frameWidth / frameHeight;
    if (w > width)
    {
        w = width;
        h = w * frameHeight / frameWidth;
    }
    *gameWidth = w > 0 ? w : 1;
    *gameHeight = h > 0 ? h : 1;
}

// Duplicate the smoothed 2x samples before the final linear interpolation.
// This halves the transition width at high output resolutions. Expand in
// reverse so the caller can reuse the texture upload buffer.
static inline void HdDoubleInPlace(uint32_t *frame, int width, int height)
{
    for (int y = height - 1; y >= 0; --y)
        for (int x = width - 1; x >= 0; --x)
        {
            uint32_t color = frame[y * width + x];
            uint32_t *out = frame + y * width * 4 + x * 2;
            out[0] = out[1] = out[2 * width] = out[2 * width + 1] = color;
        }
}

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
