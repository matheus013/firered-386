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
# SDL2 may request an entire legacy ring in a single callback. Keep one
# extra callback in reserve and explicitly silence any unfilled tail.
change("sdlSoundCapacity = sdlSoundSamples * 2;", "sdlSoundCapacity = sdlSoundSamples * 4;")
change("SDL_AudioSpec audio;", "SDL_AudioSpec audio{};")
change("static void soundCallback(void *, u8 *stream, int len)", """
struct AudioStats {
  unsigned long long callbacks, requested, consumed, nonzero;
  int peak;
};
static AudioStats audioStats;
static bool audioDiagnostics;
static void soundCallback(void *, u8 *stream, int len)""")
change("  if (len <= 0 || !emulating)\n    return;", """  if (len <= 0) return;
  SDL_memset(stream, 0, len);
  const u8 *start = stream;
  const int requested = len;""")
change("  SDL_CondSignal(sdlSoundCond);\n  SDL_mutexV(sdlSoundMutex);\n}\n\nvoid systemWriteDataToSoundBuffer()", """
  SDL_CondSignal(sdlSoundCond);
  SDL_mutexV(sdlSoundMutex);
  if (audioDiagnostics) {
    ++audioStats.callbacks;
    audioStats.requested += requested;
    audioStats.consumed += stream - start;
    for (; stream - start >= 2; start += 2) {
      Sint16 sample;
      SDL_memcpy(&sample, start, sizeof sample);
      const int magnitude = SDL_abs(int(sample));
      if (magnitude) ++audioStats.nonzero;
      if (magnitude > audioStats.peak) audioStats.peak = magnitude;
    }
  }
}

void systemWriteDataToSoundBuffer()""")
change("  sdlSoundMutex = SDL_CreateMutex();", """  sdlSoundMutex = SDL_CreateMutex();
  if (!sdlSoundCond || !sdlSoundMutex) {
    SDL_CloseAudio();
    if (sdlSoundCond) SDL_DestroyCond(sdlSoundCond);
    if (sdlSoundMutex) SDL_DestroyMutex(sdlSoundMutex);
    return false;
  }
  audioStats = {};
  audioDiagnostics = SDL_getenv("VBA_AUDIO_STATS") != nullptr;""")
# Close the device before freeing the mutex and condition used by the callback.
remove("  SDL_mutexP(sdlSoundMutex);\n  int iSave = emulating;", "  systemSoundOn = false;")
change("void systemSoundShutdown()\n{", r"""void systemSoundShutdown()
{
  if (!systemSoundOn) return;
  SDL_CloseAudio();
  SDL_DestroyCond(sdlSoundCond);
  SDL_DestroyMutex(sdlSoundMutex);
  sdlSoundCond = nullptr;
  sdlSoundMutex = nullptr;
  if (audioDiagnostics) {
    fprintf(stderr, "VBA_AUDIO driver=%s callbacks=%llu requested=%llu consumed=%llu nonzero=%llu peak=%d\n",
            SDL_GetCurrentAudioDriver(), audioStats.callbacks, audioStats.requested,
            audioStats.consumed, audioStats.nonzero, audioStats.peak);
  }""")
Path(sys.argv[2]).write_text(source, encoding="latin1")
