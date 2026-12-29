"""Compile production play_time.c with a simulated wall clock for 1x and 10x."""
from pathlib import Path
import tempfile
import subprocess
import re

source = (Path(__file__).resolve().parents[1] / 'src/play_time.c').read_text()
source = re.sub(r'^#include .*$', '', source, flags=re.M)
harness = r"""
#include <stdint.h>
#include <assert.h>
typedef uint8_t u8;
typedef uint32_t u32;
struct { int playTimeHours, playTimeMinutes, playTimeSeconds, playTimeVBlanks; } save, *gSaveBlock2Ptr = &save;
struct { int newKeys; } gMain;
static u32 now, ticks;
static u32 SDL_GetTicks(void) { return now; }
void Daycare_TickPerfectEgg(void) { ++ticks; }
void PlayTimeCounter_SetToMax(void);
"""
test = r"""
int main(void) {
    for (unsigned speed = 1; speed <= 10; speed += 9) {
        now = UINT32_MAX - 500;
        ticks = 0;
        PlayTimeCounter_Reset();
        PlayTimeCounter_Start();
        for (unsigned sec = 0; sec < 3600; ++sec) {
            u32 start = now;
            unsigned frames = 60 * speed;
            for (unsigned frame = 1; frame <= frames; ++frame) {
                now = start + frame * 1000 / frames;
                gMain.newKeys = frame == 1;
                PlayTimeCounter_Update();
                assert(ticks == sec + (frame == frames));
            }
        }
        assert(ticks == 3600);
        gMain.newKeys = 0;
        for (int i = 0; i < 120; i++) { now += 1000; PlayTimeCounter_Update(); }
        assert(ticks == 3659);
        PlayTimeCounter_Stop();
        now += 1200000;
        PlayTimeCounter_Start();
        gMain.newKeys = 1;
        PlayTimeCounter_Update();
        assert(ticks == 3659);
    }
}
"""
with tempfile.TemporaryDirectory() as d:
    exe = Path(d) / 'clock'
    subprocess.run(['gcc', '-std=c99', '-O2', '-DFIRERED_DESKTOP', '-x', 'c', '-', '-o', exe],
                   input=harness + source + test, text=True, check=True)
    subprocess.run([exe], check=True)
print('PASS simulated desktop 1x/10x, 3600 seconds, timer wrap, idle and resume')
