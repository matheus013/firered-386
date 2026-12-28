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
    std::filesystem::remove(path);
    std::filesystem::remove(dir);
    modernVideoQuit();
    SDL_Quit();
}
