"""Check a visible Castform under real map weather, without overriding the climate."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

# A short unobstructed row in each area. Walking reveals the follower.
CASES = [
    ("MAP_HOENN_DEWFORD_TOWN", 2, 7, 440),
    ("MAP_JOHTO_OLIVINE_CITY", 13, 44, 441),
    ("MAP_JOHTO_CIANWOOD_CITY", 29, 47, 441),
    ("MAP_JOHTO_LAKE_OF_RAGE", 37, 42, 441),
    ("MAP_JOHTO_MT_SILVER_SNOW", 8, 19, 442),
    ("MAP_JOHTO_MT_SILVER_SUMMIT", 8, 19, 442),
]
PROBE = """
u16 ReadWalkingSheet(void)
{
    u8 i;
    for (i = 0; i < MAX_SPRITES; ++i)
        if (gSprites[i].inUse && !gSprites[i].invisible && gSprites[i].template == &sFollowerTemplate)
            return gSprites[i].sIcon;
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME.resolve() or not (build/"pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable GBA build")
    out = build/"weather"
    out.mkdir(exist_ok=True)
    paths = [[(m, x, y), ("RIGHT", m, x+1, y), ("RIGHT", m, x+2, y)] for m, x, y, _ in CASES]
    setup = driver.SETUP.replace("SPECIES_BLASTOISE", "SPECIES_CASTFORM")
    anchor = "        if (step->shot) gPilotShot = step->shot;"
    hook = "u16 ReadWalkingSheet(void);\n" + driver.replace_once(driver.HOOK, anchor, """
        gPilotResult[20] = ReadWalkingSheet();
        gPilotResult[21] = ReadWalkingSheet() >> 8;
""" + anchor)
    src = build/"src/party_follower.c"
    original = src.read_bytes()
    try:
        src.write_bytes(original + PROBE.encode())
        with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
            run_paths(build, out, paths, baseline=args.baseline)
    finally:
        src.write_bytes(original)
    rows = re.findall(r"case=(\d+) stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    for i, raw in rows:
        area, _, _, sheet = CASES[int(i)-1]
        actual = int.from_bytes(bytes.fromhex(raw)[20:22], "little")
        print(area, actual)
        assert actual == (385 if args.baseline else sheet), area


if __name__ == "__main__":
    main()
