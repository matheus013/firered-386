// Windows console test. Link with the same x86 SDL2 SDK as the native game.
#define COBJMACROS
#define SDL_MAIN_HANDLED
#include <d3d11.h>
#include <SDL.h>
#include <stdlib.h>
#include <stdio.h>
#include "../native/runtime/src/platform/pixel_hd.h"

enum { W = 3840, H = 2160, N = 120 };
#define CHECK(test) do { if (!(test)) { fprintf(stderr, "%d: %s failed (%s)\n", __LINE__, #test, SDL_GetError()); exit(1); } } while(0)
#define DX(call) do { HRESULT hr_ = (call); if (FAILED(hr_)) { fprintf(stderr, "%d: DX %08lx\n", __LINE__, (unsigned long)hr_); exit(1); } } while(0)

static void AdapterName(ID3D11Device *device)
{
    IDXGIDevice *gfx;
    IDXGIAdapter *adapter;
    DXGI_ADAPTER_DESC desc;
    char name[512];
    DX(ID3D11Device_QueryInterface(device, &IID_IDXGIDevice, (void **)&gfx));
    DX(IDXGIDevice_GetAdapter(gfx, &adapter));
    DX(IDXGIAdapter_GetDesc(adapter, &desc));
    CHECK(desc.VendorId && desc.VendorId != 0x1414);
    CHECK(WideCharToMultiByte(CP_UTF8, 0, desc.Description, -1, name, sizeof(name), NULL, NULL));
    printf("adapter=%s\nvendor=%04x\n", name, desc.VendorId);
    IDXGIAdapter_Release(adapter);
    IDXGIDevice_Release(gfx);
}

static ID3D11Asynchronous *NewQuery(ID3D11Device *device, D3D11_QUERY type)
{
    ID3D11Query *query;
    D3D11_QUERY_DESC desc = {type, 0};
    DX(ID3D11Device_CreateQuery(device, &desc, &query));
    return (ID3D11Asynchronous *)query;
}

static void WaitForQuery(ID3D11DeviceContext *ctx, ID3D11Asynchronous *q, void *data, UINT size)
{
    DWORD t = GetTickCount();
    HRESULT hr;
    while ((hr = ID3D11DeviceContext_GetData(ctx, q, data, size, 0)) == S_FALSE)
    {
        CHECK(GetTickCount() - t < 8000);
        Sleep(1);
    }
    DX(hr);
}

static void Draw(SDL_Renderer *renderer, SDL_Texture *texture, SDL_Rect *src, SDL_Rect *dst)
{
    CHECK(SDL_RenderClear(renderer) == 0);
    CHECK(SDL_RenderCopy(renderer, texture, src, dst) == 0);
    CHECK(SDL_RenderFlush(renderer) == 0);
}

static double DrawTiming(ID3D11Device *device, SDL_Renderer *renderer, SDL_Texture *texture,
                         SDL_Rect *src, SDL_Rect *dst)
{
    ID3D11DeviceContext *ctx;
    ID3D11Device_GetImmediateContext(device, &ctx);
    ID3D11Asynchronous *period = NewQuery(device, D3D11_QUERY_TIMESTAMP_DISJOINT);
    ID3D11Asynchronous *start = NewQuery(device, D3D11_QUERY_TIMESTAMP);
    ID3D11Asynchronous *stop = NewQuery(device, D3D11_QUERY_TIMESTAMP);
    D3D11_QUERY_DATA_TIMESTAMP_DISJOINT freq;
    UINT64 a, b;
    ID3D11DeviceContext_Begin(ctx, period);
    ID3D11DeviceContext_End(ctx, start);
    for (int i = 0; i < N; ++i)
        Draw(renderer, texture, src, dst);
    ID3D11DeviceContext_End(ctx, stop);
    ID3D11DeviceContext_End(ctx, period);
    ID3D11DeviceContext_Flush(ctx);
    WaitForQuery(ctx, period, &freq, sizeof(freq));
    WaitForQuery(ctx, start, &a, sizeof(a));
    WaitForQuery(ctx, stop, &b, sizeof(b));
    CHECK(!freq.Disjoint && freq.Frequency && b > a);
    ID3D11Asynchronous_Release(period);
    ID3D11Asynchronous_Release(start);
    ID3D11Asynchronous_Release(stop);
    ID3D11DeviceContext_Release(ctx);
    return (b - a) * 1000.0 / freq.Frequency / N;
}

static void Probe(SDL_Renderer *renderer, ID3D11Device *device, SDL_Surface *input, int scale)
{
    static uint32_t pixels[1280 * 640];
    SDL_Rect src = {0, 0, input->w * scale, input->h * scale};
    SDL_Rect dst;
    FitGameViewport(W, H, input->w, input->h, 0, &dst.w, &dst.h);
    dst.x = (W - dst.w) / 2;
    dst.y = (H - dst.h) / 2;
    SDL_Texture *texture = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_ARGB8888,
        SDL_TEXTUREACCESS_STREAMING, 320 * scale, src.h);
    CHECK(texture);
    CHECK(SDL_SetTextureScaleMode(texture, scale == 1 ? SDL_ScaleModeNearest : SDL_ScaleModeLinear) == 0);
    SDL_Surface *capture = SDL_CreateRGBSurfaceWithFormat(0, W, H, 32, SDL_PIXELFORMAT_ARGB8888);
    CHECK(capture);
    Uint64 start = 0;
    for (int i = -10; i < N; ++i)
    {
        if (i == 0)
            start = SDL_GetPerformanceCounter();
        if (scale > 1)
        {
            HdFrame(input->pixels, pixels, input->w, input->h);
            if (scale == 4)
                HdDoubleInPlace(pixels, input->w * 2, input->h * 2);
        }
        CHECK(SDL_UpdateTexture(texture, &src, scale > 1 ? pixels : input->pixels, src.w * 4) == 0);
        Draw(renderer, texture, &src, &dst);
    }
    CHECK(SDL_RenderReadPixels(renderer, NULL, capture->format->format, capture->pixels, capture->pitch) == 0);
    double ms = 1000.0 * (SDL_GetPerformanceCounter() - start) / SDL_GetPerformanceFrequency() / N;
    double gpu = DrawTiming(device, renderer, texture, &src, &dst);
    char name[32];
    snprintf(name, sizeof(name), "frame%d.bmp", scale);
    CHECK(SDL_SaveBMP(capture, name) == 0);
    printf("scale%d_ms=%.6f\nscale%d_draw_ms=%.6f\n", scale, ms, scale, gpu);
    SDL_FreeSurface(capture);
    SDL_DestroyTexture(texture);
}

int main(int argc, char **argv)
{
    CHECK(argc == 2);
    SDL_SetMainReady();
    CHECK(SDL_Init(SDL_INIT_VIDEO) == 0);
    SDL_Window *window = SDL_CreateWindow("4K probe", 0, 0, 320, 160, SDL_WINDOW_HIDDEN);
    CHECK(window && SDL_SetHint(SDL_HINT_RENDER_DRIVER, "direct3d11"));
    SDL_Renderer *renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_TARGETTEXTURE);
    SDL_RendererInfo info;
    CHECK(renderer && !SDL_GetRendererInfo(renderer, &info));
    CHECK((info.flags & SDL_RENDERER_ACCELERATED) && !SDL_strcmp(info.name, "direct3d11"));
    ID3D11Device *device = SDL_RenderGetD3D11Device(renderer);
    CHECK(device);
    AdapterName(device);
    SDL_Texture *target = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, W, H);
    CHECK(target && !SDL_SetRenderTarget(renderer, target));
    int w, h;
    CHECK(!SDL_GetRendererOutputSize(renderer, &w, &h) && w == W && h == H);
    SDL_Surface *file = SDL_LoadBMP(argv[1]);
    CHECK(file);
    SDL_Surface *input = SDL_ConvertSurfaceFormat(file, SDL_PIXELFORMAT_ARGB8888, 0);
    CHECK(input && input->h == 160 && (input->w == 240 || input->w == 320) && input->pitch == input->w * 4);
    printf("backend=%s\nsize=%dx%d\nframes=%d\ninput=%dx%d\n", info.name, w, h, N, input->w, input->h);
    for (int scale = 1; scale <= 4; scale *= 2)
        Probe(renderer, device, input, scale);
    SDL_FreeSurface(file);
    SDL_FreeSurface(input);
    SDL_SetRenderTarget(renderer, NULL);
    SDL_DestroyTexture(target);
    ID3D11Device_Release(device);
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
