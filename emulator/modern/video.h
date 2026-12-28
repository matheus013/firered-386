#pragma once
#include <SDL.h>

SDL_Surface *modernVideoMode(int width, int height, int bpp, Uint32 flags);
int modernPresent(SDL_Surface *surface);
void modernTitle(const char *title, const char *icon);
void modernVideoQuit();
bool modernVideoEvent(const SDL_Event &event);
