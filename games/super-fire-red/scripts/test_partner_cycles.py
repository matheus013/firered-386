"""Run production follower drawing with mock tiles, no ROM and no emulator."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[1]
HEADER = """
#include "constants/species.h"
#include <stddef.h>
#include <stdio.h>
typedef unsigned char u8, bool8;
typedef unsigned short u16;
typedef short s16;
typedef signed char s8;
#include "constants/metatile_behaviors.h"
#define MetatileBehavior_IsSand(b) ((b)==MB_SAND)
#define MetatileBehavior_IsPokeGrass(b) ((b)==MB_TALL_GRASS)
#define GWORLD_CASTFORM
#define GWORLD_PARTNERS
#define FALSE 0
#define TRUE 1
#define ARRAY_COUNT(a) (sizeof(a)/sizeof(*a))
#define HasPartnerFrames(icon) TRUE
#define UpdateGreeting(sprite, remaining) 0
#define FieldGraphics(icon) NULL
#define RequestSpriteCopy(a,b,c) ((void)0)
#define GetMonIconTiles(icon, shiny) ((u8*)0)
#define ICON_BYTES 512
struct Sprite {
    s16 data[8], x, y;
    u8 invisible, animCmdIndex;
    struct { u8 matrixNum; } oam;
};
struct ObjectEventGraphicsInfo {
    struct { const void *data; u16 size; } images[3];
};
static const struct { u8 frames[6][1]; } gPartnerFrames[443];
"""
MAIN = """
int main(void) {
    int n = 0;
    for (int species = 1; species <= 442; ++species) {
        if ((species >= 252 && species <= 276) || species == SPECIES_EGG) continue;
        for (int heading = 0; heading < 4; ++heading) {
            struct Sprite s = {0};
            int moved = 0;
            s.sIcon = species;
            s.sLeaderX = (heading == 2) - (heading == 3);
            s.sLeaderY = (heading == 0) - (heading == 1);
            for (int i = 0; i < 256; ++i) {
                s.x = 0;
                s.y = 6;
                DrawFollower(&s, 0);
                if (s.animCmdIndex >= 6 || s.x < -6 || s.x > 6 || s.y < -6 || s.y > 6) {
                    fprintf(stderr, "invalid pose species=%d heading=%d tick=%d\\n", species, heading, i);
                    return 1;
                }
                if (i < 80 && (s.x || s.y || (s.animCmdIndex & 1)))
                    moved = 1;
            }
            if (!moved || IdleTick(&s)) {
                fprintf(stderr, "invalid cycle species=%d heading=%d\\n", species, heading);
                return 2;
            }
            const u8 grounds[] = {MB_NORMAL, MB_SAND, MB_TALL_GRASS, MB_PUDDLE, MB_SHALLOW_WATER};
            for (int g = 0; g < 5; ++g) {
                for (int remaining = 16; remaining >= 0; --remaining) {
                    int lift = TerrainStep(&s, grounds[g], remaining);
                    if (lift < -2 || lift > 1 || ((remaining == 0 || remaining == 16 || !g) && lift)
                        || (heading == 1 && lift < -1)
                        || (PartnerMotionIcon(species) == SPECIES_CASTFORM && lift))
                        return 3;
                }
            }
            ++n;
        }
    }
    return n != 416 * 4;
}
"""


def main():
    source = (GAME / "src/party_follower.c").read_text(encoding="utf8")
    groups = source[source.index("static const struct ObjectEventGraphicsInfo *BugGraphics"):
                    source.index("static const struct ObjectEventGraphicsInfo *LookupFieldGraphics")]
    # These lookups only distinguish a valid sheet from a missing one.
    groups = re.sub(r"return &s\w+\[.*?\];", "return &dummy;", groups)
    clock = source[source.index("#define sIcon "):source.index("static bool8 IsDevonLab")]
    forms = source[source.index("// Pack-only graphics IDs"):source.index("static u16 CastformSheet")]
    terrain = source[source.index("static s16 TerrainStep"):source.index("static void EaseEaveOffset")]
    draw = source[source.index("enum {\n    MOTION_NONE"):source.index("// A walkable foreground tile")]
    with tempfile.TemporaryDirectory() as folder:
        c = Path(folder) / "cycles.c"
        c.write_text(HEADER + "static struct ObjectEventGraphicsInfo dummy;\n" +
                     groups + clock + forms + draw + terrain + MAIN, encoding="utf8")
        exe = c.with_suffix(".exe")
        subprocess.run([*shlex.split(os.getenv("CC", "cc")), "-O2", "-I", GAME / "include",
                        c, "-o", exe], check=True)
        subprocess.run([exe], check=True)
    print("PASS 416 sheets x 4 directions x (256 idle frames + 5 surfaces x 17 offsets) with mock tiles")


if __name__ == "__main__":
    main()
