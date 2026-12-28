"""Build a private SDL2 translation unit without modifying the SDL1 fork."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="latin1")


def change(old, new):
    global source
    if old not in source:
        raise ValueError(f"Missing VBA anchor: {old}")
    source = source.replace(old, new)


def remove(start, end):
    first = source.index(start)
    change(source[first:source.index(end, first)], "")


remove("void Init_Overlay(SDL_Surface *gbascreen", "void systemGbBorderOn()")
remove("void Init_Overlay(SDL_Surface *surface", "void Draw_Overlay")
change("void Draw_Overlay(SDL_Surface *surface, int size);", "")
change("SDL_Overlay *overlay = NULL;", "")
change("SDL_Rect overlay_rect;", "")
remove("  -Y, --yuv=", "  -b, --bios=")
remove("    case 'Y':", "    case 'G':")
remove("  if(yuv) {\n    Init_Overlay", "  if(systemColorDepth != 16")
remove("  if(yuv) {\n    Draw_Overlay", "  SDL_LockSurface(surface);")
change("    if(yuv)\n      option = 0;", "")
change('  { "yuv", required_argument, 0, \'Y\' },', "")
change('#include "SDL.h"', '#include "video.h"')
change("SDL_SetVideoMode", "modernVideoMode")
change("          modernVideoMode(", "          surface = modernVideoMode(")
change("SDL_WM_SetCaption", "modernTitle")
change("SDL_Flip(surface);", "if (modernPresent(surface) < 0) emulating = 0;")
change("SDL_Quit();", "modernVideoQuit(); SDL_Quit();")
change("SDL_ANYFORMAT|SDL_HWSURFACE|SDL_DOUBLEBUF|", "")
change("SDL_FULLSCREEN", "SDL_WINDOW_FULLSCREEN_DESKTOP")
change("KMOD_META", "KMOD_GUI")
change("SDLKey", "SDL_Keycode")
change("while(SDL_PollEvent(&event)) {", """while(SDL_PollEvent(&event)) {
    if (modernVideoEvent(event)) continue;""")
change("SDL_ACTIVEEVENT", "SDL_WINDOWEVENT")
change("event.active.state & SDL_APPINPUTFOCUS", """event.window.event == SDL_WINDOWEVENT_FOCUS_GAINED ||
                               event.window.event == SDL_WINDOWEVENT_FOCUS_LOST""")
change("active = event.active.gain;", "active = event.window.event == SDL_WINDOWEVENT_FOCUS_GAINED;")
# Joypad settings encode SDL 1.2 keyboard IDs in the low twelve bits.
keys = {"UP": 273, "DOWN": 274, "RIGHT": 275, "LEFT": 276, "F12": 293}
keys.update({f"KP{i}": 256+i for i in range(10)})
cases = []
for name, number in keys.items():
    key = "SDLK_" + name
    if key in source:
        change(key, str(number))
    cases.append(f"  case {key.replace('KP', 'KP_')}: key = {number}; break;")
anchor = "void sdlUpdateKey(int key, bool down)\n{"
change(anchor, anchor + "\n  switch(key) {\n" + "\n".join(cases) + "\n  }")
change("joypad[4][KEY_", "joypad[3][KEY_")
# The RGB888 framebuffer has a guard row just like the 16-bit framebuffer.
change("if(systemColorDepth == 16)\n      src += srcPitch;",
       "if(systemColorDepth != 24)\n      src += srcPitch;")
change("FNT:Y:G:", "FNT:G:")
change("\n  frameSkip = 2;", "\n  frameSkip = 0;")
Path(sys.argv[2]).write_text(source, encoding="latin1")
