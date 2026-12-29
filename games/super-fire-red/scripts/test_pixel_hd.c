#include <assert.h>
#include "../native/runtime/src/platform/pixel_hd.h"

static void TestViewport(void)
{
    int w, h;
    FitGameViewport(3840, 2160, 240, 160, 0, &w, &h);
    assert(w == 2880 && h == 1920);
    FitGameViewport(2560, 1440, 320, 160, 0, &w, &h);
    assert(w == 2560 && h == 1280);
    FitGameViewport(800, 600, 320, 160, 0, &w, &h);
    assert(w == 800 && h == 400);
    FitGameViewport(144, 180, 240, 160, 1, &w, &h);
    assert(w == 144 && h == 96);
    FitGameViewport(1920, 1080, 240, 160, 1, &w, &h);
    assert(w == 1440 && h == 960);
    FitGameViewport(0, 0, 320, 160, 1, &w, &h);
    assert(!w && !h);
}

static void TestSharpHd(int width)
{
    static uint32_t source[320 * 160], reference[640 * 320], expanded[1280 * 640 + 1];
    for (int i = 0; i < width * 160; i++)
        source[i] = ((i % width + i / width) % 7) ? 0xff221144 : 0xffdddd88;
    HdFrame(source, reference, width, 160);
    HdFrame(source, expanded, width, 160);
    expanded[width * 4 * 640] = 0x12345678;
    HdDoubleInPlace(expanded, width * 2, 320);
    assert(expanded[width * 4 * 640] == 0x12345678);
    for (int y = 0; y < 640; ++y)
        for (int x = 0; x < width * 4; ++x)
            assert(expanded[y * width * 4 + x] == reference[y / 2 * width * 2 + x / 2]);
}

int main(void)
{
    static uint32_t src[320 * 160], dst[640 * 320];
    TestViewport();
    TestSharpHd(240);
    TestSharpHd(320);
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
