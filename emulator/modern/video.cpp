#include "video.h"
#include "../vba-link/src/win32/GpuOutput.h"
#include <cstdlib>
#include <cstring>
#include <string>

namespace {
SDL_Window *window;
SDL_Renderer *renderer;
SDL_Texture *texture;
SDL_Surface *screen;
std::string caption = "VBA Link Modern";
int preset = 0;
enum Filter { Nearest, Smooth, Integer };
Filter filter = Nearest;
unsigned frames, stopAt;

void updateFilter()
{
    if (texture)
        SDL_SetTextureScaleMode(texture, filter == Smooth ? SDL_ScaleModeLinear : SDL_ScaleModeNearest);
}

void capture()
{
    const char *file = SDL_getenv("VBA_CAPTURE");
    if (!file || !*file) return;
    int w, h;
    if (SDL_GetRendererOutputSize(renderer, &w, &h)) return;
    auto *shot = SDL_CreateRGBSurfaceWithFormat(0, w, h, 32, SDL_PIXELFORMAT_ARGB8888);
    if (!shot || SDL_RenderReadPixels(renderer, nullptr, SDL_PIXELFORMAT_ARGB8888,
                                     shot->pixels, shot->pitch) || SDL_SaveBMP(shot, file))
        SDL_Log("Capture failed: %s", SDL_GetError());
    SDL_FreeSurface(shot);
}

void announce()
{
    const char *names[] = {"Nearest", "Smooth", "Integer"};
    int w=0, h=0;
    SDL_GetRendererOutputSize(renderer, &w, &h);
    std::string message = caption + " | " + std::to_string(w) + "x" + std::to_string(h) + " | " + names[filter];
    SDL_SetWindowTitle(window, message.c_str());
}
}

SDL_Surface *modernVideoMode(int width, int height, int, Uint32 flags)
{
    if (width <= 0 || height <= 0) return nullptr;
    const Uint32 fullscreen = flags & SDL_WINDOW_FULLSCREEN ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0;
    if (!window) {
        const char *resolution = SDL_getenv("VBA_RESOLUTION");
        if (resolution)
            for (int i=0; i<4; ++i)
                if (GpuPreset(i).h == std::atoi(resolution)) preset=i;
        const char *mode = SDL_getenv("VBA_FILTER");
        if (mode && !std::strcmp(mode,"smooth")) filter=Smooth;
        if (mode && !std::strcmp(mode,"integer")) filter=Integer;
        const char *limit = SDL_getenv("VBA_FRAMES");
        stopAt = limit ? std::strtoul(limit,nullptr,10) : 0;
        auto size = GpuPreset(preset);
        window = SDL_CreateWindow(caption.c_str(), SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                                  size.w, size.h, SDL_WINDOW_RESIZABLE | fullscreen);
        if (!window) return nullptr;
        renderer = SDL_CreateRenderer(window,-1,SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
        if (!renderer) renderer = SDL_CreateRenderer(window,-1,SDL_RENDERER_ACCELERATED);
        if (!renderer) renderer = SDL_CreateRenderer(window,-1,SDL_RENDERER_SOFTWARE);
        if (!renderer) { modernVideoQuit(); return nullptr; }
        SDL_RendererInfo info{};
        if (!SDL_GetRendererInfo(renderer,&info)) SDL_Log("VBA Link video backend: %s",info.name);
    } else if (SDL_SetWindowFullscreen(window,fullscreen)) {
        SDL_Log("Fullscreen failed: %s",SDL_GetError());
    }
    if (screen && screen->w==width && screen->h==height) return screen;
    auto *next = SDL_CreateRGBSurfaceWithFormat(0,width,height,32,SDL_PIXELFORMAT_RGB888);
    auto *upload = SDL_CreateTexture(renderer,SDL_PIXELFORMAT_RGB888,SDL_TEXTUREACCESS_STREAMING,width,height);
    if (!next || !upload) {
        SDL_FreeSurface(next);
        if (upload) SDL_DestroyTexture(upload);
        return nullptr;
    }
    if (texture) SDL_DestroyTexture(texture);
    SDL_FreeSurface(screen);
    texture=upload;
    screen=next;
    updateFilter();
    announce();
    return screen;
}

int modernPresent(SDL_Surface *surface)
{
    if (!surface || surface != screen || !texture) return -1;
    int w,h;
    if (SDL_GetRendererOutputSize(renderer,&w,&h)) return -1;
    const auto fit = GpuFit(w,h,surface->w,surface->h,0,filter==Integer);
    SDL_Rect rect{(w-fit.w)/2,(h-fit.h)/2,fit.w,fit.h};
    SDL_SetRenderDrawColor(renderer,0,0,0,255);
    if (SDL_UpdateTexture(texture,nullptr,surface->pixels,surface->pitch)
        || SDL_RenderClear(renderer) || SDL_RenderCopy(renderer,texture,nullptr,&rect)) return -1;
    const bool end = ++frames == stopAt && stopAt;
    if (end) capture();
    SDL_RenderPresent(renderer);
    if (end) {
        SDL_Event quit{};
        quit.type=SDL_QUIT;
        SDL_PushEvent(&quit);
    }
    return 0;
}

void modernTitle(const char *title, const char *)
{
    if (title) caption=title;
    if (window && renderer) announce();
}

bool modernVideoEvent(const SDL_Event &event)
{
    if (!window || !renderer) return false;
    if (event.type==SDL_WINDOWEVENT && event.window.event==SDL_WINDOWEVENT_SIZE_CHANGED) announce();
    if (event.type!=SDL_KEYDOWN && event.type!=SDL_KEYUP) return false;
    auto key=event.key.keysym.sym;
    if (key!=SDLK_F6 && key!=SDLK_F8) return false;
    // Bare F6/F8 remain available to the original save-state handler.
    static bool held[2] = {};
    bool &active = held[key == SDLK_F8];
    if (event.type == SDL_KEYUP) {
        bool consumed = active;
        active = false;
        return consumed;
    }
    if (!(event.key.keysym.mod & KMOD_ALT)) return false;
    active = true;
    if (event.key.repeat) return true;
    if (key==SDLK_F6) {
        filter=static_cast<Filter>((filter+1)%3);
        updateFilter();
    } else {
        preset=(preset+1)%4;
        auto size=GpuPreset(preset);
        SDL_SetWindowFullscreen(window,0);
        SDL_RestoreWindow(window);
        SDL_SetWindowSize(window,size.w,size.h);
        SDL_SetWindowPosition(window,SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED);
    }
    announce();
    return true;
}

void modernVideoQuit()
{
    if (texture) SDL_DestroyTexture(texture);
    SDL_FreeSurface(screen);
    if (renderer) SDL_DestroyRenderer(renderer);
    if (window) SDL_DestroyWindow(window);
    texture=nullptr;
    screen=nullptr;
    renderer=nullptr;
    window=nullptr;
    frames=0;
}
