// Aspect-preserving OpenGL output. Independent of MFC for geometry tests.
#ifndef VBA_GPU_OUTPUT_H
#define VBA_GPU_OUTPUT_H

struct GpuOutputSize { int w, h; };

inline GpuOutputSize GpuPreset(unsigned index)
{
    static const GpuOutputSize sizes[] = {
        {1280, 720}, {1920, 1080}, {2560, 1440}, {3840, 2160}, {0, 0}
    };
    return sizes[index < 4 ? index : 4];
}

inline bool GpuFits(GpuOutputSize mode, int desktopW, int desktopH)
{
    return mode.w > 0 && mode.h > 0 && mode.w <= desktopW && mode.h <= desktopH;
}

inline GpuOutputSize GpuFit(int w, int h, int sourceW, int sourceH, int cap, bool integer)
{
    GpuOutputSize result = {0, 0};
    if (w <= 0 || h <= 0 || sourceW <= 0 || sourceH <= 0)
        return result;
    int scale = w / sourceW < h / sourceH ? w / sourceW : h / sourceH;
    if (cap > 0 && scale >= cap) {
        result.w = sourceW * cap;
        result.h = sourceH * cap;
    } else if (integer && scale > 0) {
        result.w = sourceW * scale;
        result.h = sourceH * scale;
    } else if (w * sourceH < h * sourceW) {
        result.w = w;
        result.h = w * sourceH / sourceW;
    } else {
        result.w = h * sourceW / sourceH;
        result.h = h;
    }
    return result;
}
#endif
