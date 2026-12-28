#include "../vba-link/src/win32/GpuOutput.h"
#include <cassert>
#include <cstdio>
int main()
{
    const int resolutions[][2] = {{1280,720}, {1920,1080}, {2560,1440}, {3840,2160}};
    const int integerScale[] = {4,6,9,13};
    const int sources[][2] = {{240,160}, {160,144}, {256,224}};
    for (unsigned i = 0; i < 4; ++i) {
        GpuOutputSize mode = GpuPreset(i);
        assert(mode.w == resolutions[i][0] && mode.h == resolutions[i][1]);
        assert(GpuFits(mode, mode.w, mode.h));
        assert(!GpuFits(mode, mode.w-1, mode.h));
        assert(!GpuFits(mode, mode.w, mode.h-1));
        GpuOutputSize gba = GpuFit(mode.w, mode.h, 240, 160, 0, true);
        assert(gba.w == 240 * integerScale[i] && gba.h == 160 * integerScale[i]);
        for (unsigned j = 0; j < 3; ++j) {
            int sw = sources[j][0], sh = sources[j][1];
            GpuOutputSize smooth = GpuFit(mode.w, mode.h, sw, sh, 0, false);
            assert(smooth.h == mode.h && smooth.w == mode.h * sw / sh);
            assert(smooth.w <= mode.w);
            GpuOutputSize capped = GpuFit(mode.w, mode.h, sw, sh, 2, false);
            assert(capped.w == sw * 2 && capped.h == sh * 2);
        }
    }
    assert(!GpuFits(GpuPreset(4), 1920,1080));
    assert(GpuFit(0, 0, 240, 160, 0, true).w == 0);
    assert(GpuFit(160, 144, 240, 160, 0, true).h == 106);
    assert(GpuFit(1080, 1920, 240, 160, 0, true).w == 960);
    puts("PASS: OpenGL output presets, aspect fit, integer scaling and fallback");
}
