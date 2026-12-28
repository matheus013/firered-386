#include "video.h"
#include "../vba-link/src/win32/GpuOutput.h"
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <string>
#ifdef _WIN32
#include <d3d11.h>
#include <dxgi1_2.h>
#endif

namespace {
SDL_Window *window;
SDL_Renderer *renderer;
SDL_Texture *texture, *intermediate, *curves;
SDL_Surface *screen;
std::string caption = "VBA Link Modern";
int preset = 0;
enum Filter { Nearest, Smooth, Integer, Sharp, Curves, Contour, FilterCount };
Filter filter = Nearest;
unsigned frames, stopAt;

bool hardwareVerified()
{
#ifdef _WIN32
    auto *device = SDL_RenderGetD3D11Device(renderer);
    if (!device) return false;
    IDXGIDevice *dxgi = nullptr;
    HRESULT hr = device->QueryInterface(IID_PPV_ARGS(&dxgi));
    device->Release();
    if (FAILED(hr)) return false;
    IDXGIAdapter *adapter = nullptr;
    hr = dxgi->GetAdapter(&adapter);
    dxgi->Release();
    if (FAILED(hr)) return false;
    IDXGIAdapter1 *extended = nullptr;
    hr = adapter->QueryInterface(IID_PPV_ARGS(&extended));
    adapter->Release();
    if (FAILED(hr)) return false;
    DXGI_ADAPTER_DESC1 desc{};
    hr = extended->GetDesc1(&desc);
    extended->Release();
    if (FAILED(hr)) return false;
    char name[512]{};
    WideCharToMultiByte(CP_UTF8,0,desc.Description,-1,name,sizeof(name),nullptr,nullptr);
    bool hardware = !(desc.Flags & DXGI_ADAPTER_FLAG_SOFTWARE);
    std::fprintf(stderr,"VBA_GPU hardware=%d vendor=%04x device=%04x name=%s\n",
                 hardware,desc.VendorId,desc.DeviceId,name);
    return hardware;
#else
    return false;
#endif
}

void updateFilter()
{
    if (texture)
        SDL_SetTextureScaleMode(texture, filter == Smooth ? SDL_ScaleModeLinear : SDL_ScaleModeNearest);
}

// Preserve flat pixel centers and interpolate only over a third of each edge.
SDL_Texture *sharpPass()
{
    if (!intermediate) {
        intermediate = SDL_CreateTexture(renderer,SDL_PIXELFORMAT_ARGB8888,
                                         SDL_TEXTUREACCESS_TARGET,screen->w*3,screen->h*3);
        if (!intermediate || SDL_SetTextureScaleMode(intermediate,SDL_ScaleModeLinear)
            || SDL_SetTextureBlendMode(intermediate,SDL_BLENDMODE_NONE)) return nullptr;
        std::fprintf(stderr,"VBA_SHARP target=%dx%d\n",screen->w*3,screen->h*3);
    }
    if (SDL_SetRenderTarget(renderer,intermediate)) return nullptr;
    int result = SDL_RenderCopy(renderer,texture,nullptr,nullptr);
    if (SDL_SetRenderTarget(renderer,nullptr) || result) return nullptr;
    return intermediate;
}

// Mix one part edge into three parts center without carries between RGB channels.
Uint32 soften(Uint32 center, Uint32 edge)
{
    constexpr Uint32 rb=0xff00ff, g=0xff00;
    return ((((center&rb)*3+(edge&rb))>>2)&rb) | ((((center&g)*3+(edge&g))>>2)&g);
}

// Round a corner only where two matching neighbours form a turn.
// Keep the center and the four axial samples intact, including thin strokes.
SDL_Texture *curvePass()
{
    if (!curves) {
        curves=SDL_CreateTexture(renderer,SDL_PIXELFORMAT_RGB888,SDL_TEXTUREACCESS_STREAMING,
                                 screen->w*3,screen->h*3);
        if (!curves) return nullptr;
        if (SDL_SetTextureScaleMode(curves,SDL_ScaleModeLinear)) {
            SDL_DestroyTexture(curves);
            curves=nullptr;
            return nullptr;
        }
        std::fprintf(stderr,"VBA_CURVES target=%dx%d contour=%d\n",screen->w*3,screen->h*3,filter==Contour);
    }
    void *pixels;
    int pitch;
    if (SDL_LockTexture(curves,nullptr,&pixels,&pitch)) return nullptr;
    const int stride=screen->pitch/4;
    for (int y=0; y<screen->h; ++y) {
        auto *row=static_cast<const Uint32 *>(screen->pixels)+y*stride;
        auto *out=static_cast<Uint32 *>(pixels)+3*y*(pitch/4);
        for (int x=0; x<screen->w; ++x, out+=3) {
            const Uint32 center=row[x]&0xffffff;
            const Uint32 up=row[y ? x-stride : x]&0xffffff;
            const Uint32 down=row[y+1<screen->h ? x+stride : x]&0xffffff;
            const Uint32 left=row[x ? x-1 : x]&0xffffff;
            const Uint32 right=row[x+1<screen->w ? x+1 : x]&0xffffff;
            const bool turn=up!=down && left!=right;
            auto *mid=out+pitch/4;
            auto *bottom=mid+pitch/4;
            out[1]=mid[0]=mid[1]=mid[2]=bottom[1]=center;
            if (filter==Contour && turn) {
                out[0]=out[2]=bottom[0]=bottom[2]=center;
                // Only extend a diagonal if it continues beyond the local corner.
                // A square glyph corner has no continuation in either direction.
                auto matches=[&](int dx,int dy,Uint32 edge) {
                    return x+dx>=0 && x+dx<screen->w && y+dy>=0 && y+dy<screen->h
                        && (row[x+dx+dy*stride]&0xffffff)==edge;
                };
                auto corner=[&](int dx,int dy,Uint32 a,Uint32 b,Uint32 *line) {
                    if (a!=b || a==center) return;
                    bool horizontal=matches(-dx,2*dy,a) && matches(-dx,dy,center);
                    bool vertical=matches(2*dx,-dy,a) && matches(dx,-dy,center);
                    if (!horizontal && !vertical) return;
                    line[1+dx]=a;
                    if (horizontal) line[1]=soften(center,a);
                    if (vertical) mid[1+dx]=soften(center,a);
                };
                corner(-1,-1,left,up,out);
                corner(1,-1,right,up,out);
                corner(-1,1,left,down,bottom);
                corner(1,1,right,down,bottom);
                continue;
            }
            out[0]=turn && left==up ? up : center;
            out[2]=turn && right==up ? up : center;
            bottom[0]=turn && left==down ? down : center;
            bottom[2]=turn && right==down ? down : center;
        }
    }
    SDL_UnlockTexture(curves);
    return curves;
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
    const char *names[] = {"Nearest", "Smooth", "Integer", "Sharp", "Curves", "Contour"};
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
        if (mode && !std::strcmp(mode,"sharp")) filter=Sharp;
        if (mode && !std::strcmp(mode,"curves")) filter=Curves;
        if (mode && !std::strcmp(mode,"contour")) filter=Contour;
        const char *limit = SDL_getenv("VBA_FRAMES");
        stopAt = limit ? std::strtoul(limit,nullptr,10) : 0;
        auto size = GpuPreset(preset);
        window = SDL_CreateWindow(caption.c_str(), SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                                  size.w, size.h, SDL_WINDOW_RESIZABLE | fullscreen);
        if (!window) return nullptr;
        const char *backend = SDL_getenv("VBA_VIDEO");
        bool strict = backend && !std::strcmp(backend,"d3d11");
        bool software = backend && !std::strcmp(backend,"software");
        if (strict || software)
            SDL_SetHintWithPriority(SDL_HINT_RENDER_DRIVER,strict ? "direct3d11" : "software",SDL_HINT_OVERRIDE);
        if (!software) {
            renderer = SDL_CreateRenderer(window,-1,SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
            if (!renderer) renderer = SDL_CreateRenderer(window,-1,SDL_RENDERER_ACCELERATED);
        }
        if (!renderer && !strict) renderer = SDL_CreateRenderer(window,-1,SDL_RENDERER_SOFTWARE);
        SDL_RendererInfo info{};
        if (!renderer || SDL_GetRendererInfo(renderer,&info)) { modernVideoQuit(); return nullptr; }
        bool verified = !std::strcmp(info.name,"direct3d11") && hardwareVerified();
        if ((strict && !verified) || (software && !(info.flags & SDL_RENDERER_SOFTWARE))) {
            modernVideoQuit();
            SDL_SetError("Requested renderer unavailable");
            return nullptr;
        }
        std::fprintf(stderr,"VBA_VIDEO backend=%s accelerated=%d vsync=%d\n",info.name,
                     !!(info.flags & SDL_RENDERER_ACCELERATED),!!(info.flags & SDL_RENDERER_PRESENTVSYNC));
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
    if (curves) SDL_DestroyTexture(curves);
    curves=nullptr;
    if (intermediate) SDL_DestroyTexture(intermediate);
    intermediate=nullptr;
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
    SDL_Texture *source = texture;
    if ((filter==Curves || filter==Contour) && fit.h>surface->h) {
        source=curvePass();
        if (!source) {
            SDL_Log("Curves unavailable, switching to nearest: %s",SDL_GetError());
            filter=Nearest;
            source=texture;
            announce();
        }
    }
    if (source==texture && SDL_UpdateTexture(texture,nullptr,surface->pixels,surface->pitch)) return -1;
    if (filter==Sharp && fit.h>surface->h) {
        source = sharpPass();
        if (!source) {
            SDL_Log("Sharp unavailable, switching to nearest: %s",SDL_GetError());
            if (SDL_SetRenderTarget(renderer,nullptr)) return -1;
            filter=Nearest;
            source=texture;
            announce();
        }
    }
    if (SDL_RenderClear(renderer) || SDL_RenderCopy(renderer,source,nullptr,&rect)) return -1;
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
        filter=static_cast<Filter>((filter+1)%FilterCount);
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
    if (curves) SDL_DestroyTexture(curves);
    curves=nullptr;
    if (intermediate) SDL_DestroyTexture(intermediate);
    intermediate=nullptr;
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
