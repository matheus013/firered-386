#include <assert.h>
#include "../native/runtime/src/platform/pixel_hd.h"

int main(void)
{
    uint32_t src[320 * 160], dst[640 * 320];
    for (int width = 1; width <= 320; width += 1) {
        for (int i = 0; i < width * 160; ++i)
            src[i] = 0xff000000u | (i % width < width / 2 ? 0x00204060u : 0x00ffcc88u);
        HdFrame(src, dst, width, 160);
        for (int y = 0; y < 320; ++y)
            for (int x = 0; x < width * 2; ++x)
                assert(dst[y * width * 2 + x] == src[y / 2 * width + x / 2]);
    }
    uint32_t diagonal[9] = {
        0xffffffff, 0xffffffff, 0xff000000,
        0xffffffff, 0xff000000, 0xff000000,
        0xff000000, 0xff000000, 0xff000000
    };
    HdFrame(diagonal, dst, 3, 3);
    assert(dst[14] == 0xff7f7f7f);
    assert(dst[15] == 0xff000000 && dst[20] == 0xff000000 && dst[21] == 0xff000000);
    return 0;
}
