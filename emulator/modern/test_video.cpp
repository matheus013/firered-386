#include "video.h"
#include <cassert>
#include <filesystem>
#include <string>
#include <cstdio>
int main()
{
    SDL_setenv("SDL_VIDEODRIVER","dummy",1);
    SDL_setenv("VBA_FRAMES","1",1);
    const auto dir = std::filesystem::temp_directory_path() / ("vba-video-" + std::to_string(SDL_GetPerformanceCounter()));
    assert(std::filesystem::create_directory(dir));
    const auto path = (dir / "test-output.bmp").string();
    SDL_setenv("VBA_CAPTURE",path.c_str(),1);
    SDL_setenv("VBA_RESOLUTION","1080",1);
    assert(SDL_Init(SDL_INIT_VIDEO)==0);
    SDL_Surface *src=modernVideoMode(240,160,32,0);
    assert(src && src->pitch==960);
    assert(src==modernVideoMode(240,160,32,0));
    SDL_FillRect(src,nullptr,0x00ffffff);
    SDL_Event key{};
    key.type=SDL_KEYDOWN;
    key.key.keysym.sym=SDLK_F6;
    assert(!modernVideoEvent(key));
    key.key.keysym.mod=KMOD_ALT;
    assert(modernVideoEvent(key));
    key.type=SDL_KEYUP;
    key.key.keysym.mod=0;
    assert(modernVideoEvent(key));
    assert(modernPresent(src)==0);
    SDL_Surface *shot=SDL_LoadBMP(path.c_str());
    assert(shot && shot->w==1920 && shot->h==1080);
    auto *rgb=SDL_ConvertSurfaceFormat(shot,SDL_PIXELFORMAT_RGB888,0);
    auto *row=(Uint32*)((Uint8*)rgb->pixels+540*rgb->pitch);
    assert(!(row[149]&0xffffff) && (row[150]&0xffffff)==0xffffff);
    assert(!(row[1770]&0xffffff) && (row[1769]&0xffffff)==0xffffff);
    SDL_FreeSurface(rgb);
    SDL_FreeSurface(shot);
    modernVideoQuit();
    // At 9x a 3x prescale should blend only the two samples next to an edge.
    SDL_setenv("VBA_FILTER","sharp",1);
    SDL_setenv("VBA_RESOLUTION","1440",1);
    src=modernVideoMode(240,160,32,0);
    assert(src);
    SDL_Rect right{120,0,120,160};
    SDL_FillRect(src,nullptr,0);
    SDL_FillRect(src,&right,0x00ffffff);
    assert(modernPresent(src)==0);
    shot=SDL_LoadBMP(path.c_str());
    assert(shot && shot->w==2560 && shot->h==1440);
    rgb=SDL_ConvertSurfaceFormat(shot,SDL_PIXELFORMAT_RGB888,0);
    assert(rgb);
    row=(Uint32*)((Uint8*)rgb->pixels+720*rgb->pitch);
    assert((row[1277]&255)==0 && (row[1282]&255)==255);
    assert((row[1279]&255)>0 && (row[1280]&255)<255);
    assert((row[1279]&255)<(row[1280]&255));
    SDL_FreeSurface(rgb);
    SDL_FreeSurface(shot);
    modernVideoQuit();
    // At 9x the first 3x3 corner sample is replaced, but the center,
    // the straight edge and an isolated dot retain the original color.
    SDL_setenv("VBA_FILTER","curves",1);
    src=modernVideoMode(240,160,32,0);
    assert(src);
    SDL_Rect quadrant{120,80,120,80}, dot{100,80,1,1};
    SDL_FillRect(src,nullptr,0);
    SDL_FillRect(src,&quadrant,0xffffff);
    SDL_FillRect(src,&dot,0xffffff);
    assert(modernPresent(src)==0);
    shot=SDL_LoadBMP(path.c_str());
    assert(shot);
    rgb=SDL_ConvertSurfaceFormat(shot,SDL_PIXELFORMAT_RGB888,0);
    assert(rgb);
    auto pixel=[&](int x,int y) {
        return ((Uint32*)((Uint8*)rgb->pixels+y*rgb->pitch))[x]&255;
    };
    // SDL software linear sampling rounds fractional weights at pixel centers.
    assert(pixel(1281,721)==0 && pixel(1284,724)>=250);
    assert(pixel(1290,721)>=250 && pixel(1281,730)>=250);
    assert(pixel(1101,721)>=250 && pixel(1104,724)>=250);
    SDL_FreeSurface(rgb);
    SDL_FreeSurface(shot);
    modernVideoQuit();
    SDL_setenv("VBA_FILTER","contour",1);
    src=modernVideoMode(240,160,32,0);
    assert(src);
    SDL_FillRect(src,nullptr,0);
    SDL_FillRect(src,&quadrant,0xffffff);
    // A 45 degree staircase and an unrelated square at the same height.
    for (int y=75;y<=85;++y) {
        SDL_Rect stair{180-y,y,10,1};
        SDL_FillRect(src,&stair,0xffffff);
    }
    assert(modernPresent(src)==0);
    shot=SDL_LoadBMP(path.c_str());
    assert(shot);
    rgb=SDL_ConvertSurfaceFormat(shot,SDL_PIXELFORMAT_RGB888,0);
    assert(rgb);
    assert(pixel(1281,721)>=245); // Square corner preserved.
    assert(pixel(1101,721)<5 && pixel(1104,724)>=250);
    assert(pixel(1104,721)>175 && pixel(1104,721)<205);
    assert(pixel(1101,724)>175 && pixel(1101,724)<205);
    SDL_FreeSurface(rgb);
    SDL_FreeSurface(shot);
    std::filesystem::remove(path);
    std::filesystem::remove(dir);
    modernVideoQuit();
    SDL_Quit();
}
