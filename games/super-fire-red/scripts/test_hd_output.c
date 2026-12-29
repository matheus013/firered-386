/* Build with cc -m32 test_hd_output.c -lSDL2 on an i386 SDL2 development host. */
#include <assert.h>
#include <SDL2/SDL.h>
#include "../native/runtime/src/platform/pixel_hd.h"

static void CheckOutput(int width, int height, int frameWidth, int scale)
{
    static uint32_t source[320 * 160], work[1280 * 640];
    int w, h;
    FitGameViewport(width, height, frameWidth, 160, 0, &w, &h);
    SDL_Rect dst = {(width - w) / 2, (height - h) / 2, w, h};
    assert(dst.x >= 0 && dst.y >= 0 && w > 0 && h > 0);
    for (int i = 0; i < frameWidth * 160; ++i)
        source[i] = i % frameWidth < frameWidth / 2 ? 0xffff0000 : 0xff00ff00;
    HdFrame(source, work, frameWidth, 160);
    if (scale == 4)
        HdDoubleInPlace(work, frameWidth * 2, 320);
    SDL_Surface *surface = SDL_CreateRGBSurfaceWithFormat(0, width, height, 32, SDL_PIXELFORMAT_ARGB8888);
    assert(surface);
    SDL_Renderer *renderer = SDL_CreateSoftwareRenderer(surface);
    assert(renderer);
    SDL_Texture *texture = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_ARGB8888,
        SDL_TEXTUREACCESS_STREAMING, 320 * scale, 160 * scale);
    SDL_Rect src = {0, 0, frameWidth * scale, 160 * scale};
    assert(texture && SDL_SetTextureScaleMode(texture, SDL_ScaleModeLinear) == 0);
    assert(SDL_UpdateTexture(texture, &src, work, src.w * 4) == 0);
    assert(SDL_RenderCopy(renderer, texture, &src, &dst) == 0);
    SDL_RenderPresent(renderer);
    uint32_t *row = (uint32_t *)surface->pixels + height / 2 * (surface->pitch / 4);
    assert(row[dst.x] == 0xffff0000 && row[dst.x + w - 1] == 0xff00ff00);
    SDL_DestroyTexture(texture);
    SDL_DestroyRenderer(renderer);
    SDL_FreeSurface(surface);
}

int main(void)
{
    for (int w = 240; w <= 320; w += 80)
        for (int scale = 2; scale <= 4; scale += 2)
        {
            CheckOutput(480, 480, w, scale);
            CheckOutput(1920, 1080, w, scale);
            CheckOutput(2560, 1440, w, scale);
            CheckOutput(3840, 2160, w, scale);
        }
    return 0;
}
