"""Test HM07 from the bag in a disposable, freshly compiled GBA tree."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = "MAP_HOENN_EVER_GRANDE_CITY"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--blocked", action="store_true", help="Expect to remain below the falls")
    parser.add_argument("--no-badge", action="store_true")
    parser.add_argument("--no-hm", action="store_true")
    party = parser.add_mutually_exclusive_group()
    party.add_argument("--incompatible", action="store_true")
    party.add_argument("--learned", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable build with DEWFORD_ACTIVE unset")
    out = build / "waterfall"
    out.mkdir(exist_ok=True)
    steps = [("UP", "MAP", CITY, 20, 68, 1),
             ("A", "MAP", CITY, 20, 59, 1),
             ("DOWN", "MAP", CITY, 20, 68, 1)]
    driver.instrument(build, steps, (CITY, 20, 69), source=build)
    path = build / "src/main.c"
    src = driver.replace_once(path.read_text(), "20, 69, 0, 1}", "20, 69, 1, 1}")
    src = driver.replace_once(src, "DPAD_A,", "A_BUTTON,")
    src = driver.replace_once(src, "if (step->surfing && !surf)", """if (step->keys == A_BUTTON && !arrived)
        gPilotKeys = sCoastFrames % 16 == 1 ? A_BUTTON : 0;
    else if (step->surfing && !surf)""")
    path.write_text(src)
    path = build / "src/overworld.c"
    setup = """
    move = MOVE_NONE;
    SetMonData(&gPlayerParty[0], MON_DATA_MOVE2, &move);
    SetMonData(&gPlayerParty[0], MON_DATA_MOVE3, &move);
    SetMonData(&gPlayerParty[0], MON_DATA_MOVE4, &move);
"""
    if not args.no_badge:
        setup += "    FlagSet(FLAG_BADGE07_GET);\n"
    if not args.no_hm:
        setup += "    AddBagItem(ITEM_HM07, 1);\n"
    world = path.read_text()
    if args.incompatible:
        world = driver.replace_once(world, "SPECIES_BLASTOISE, 100", "SPECIES_CATERPIE, 100")
    if args.learned:
        setup += "    move = MOVE_WATERFALL;\n    SetMonData(&gPlayerParty[0], MON_DATA_MOVE2, &move);\n"
    path.write_text('#include "global.h"\n#include "item.h"\n' + driver.replace_once(
        world, "    FlagSet(FLAG_BADGE05_GET);", "    FlagSet(FLAG_BADGE05_GET);" + setup))
    run_cases(build, out, 1)
    result = re.search(r"case=1 stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    if not result:
        raise RuntimeError("Missing mGBA record")
    row = bytes.fromhex(result[1])
    blocked = args.blocked or args.no_badge or args.incompatible or (args.no_hm and not args.learned)
    expected = (2, 1) if blocked else (4, 0)
    if (int.from_bytes(row[:2], "little"), row[7]) != expected or list(row[4:7]) != [20, 68, 1]:
        raise RuntimeError(list(row[:8]))
    print("PASS", "blocked" if blocked else "climb and descent", list(row[:8]))


if __name__ == "__main__":
    main()
