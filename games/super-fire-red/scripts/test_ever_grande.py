"""Test HM07 from the bag in a disposable, freshly compiled GBA tree."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = "MAP_HOENN_EVER_GRANDE_CITY"


def cross_victory_road(steps):
    f1, b1, b2 = ["MAP_HOENN_VICTORY_ROAD_" + suffix for suffix in ("1F", "B1F", "B2F")]
    directions = {"U": ("UP", 0, -1), "D": ("DOWN", 0, 1),
                  "L": ("LEFT", -1, 0), "R": ("RIGHT", 1, 0)}

    def walk(commands):
        _, _, floor, x, y, _ = steps[-1]
        for command in commands.split():
            key, dx, dy = directions[command[0]]
            for _ in range(int(command[1:])):
                x += dx
                y += dy
                surf = floor == b2 and ((x == 33 and 14 <= y <= 16)
                                        or (x <= 32 and y <= 14 and not (x == 18 and y == 12)))
                steps.append((key, "POS", floor, x, y, int(surf)))

    walk("U11 L2 U3 L2 U1 L8 U11 R5")
    steps.append(("RIGHT", "MAP", b1, 8, 3, 0))
    walk("D1 R1 D9 R6 U1 R6 U3 R11 D3 R2 D1 R3 D13 L6 U1")
    steps.append(("LEFT", "MAP", b2, 30, 25, 0))
    walk("R2 U2 R1 U11 L6")
    steps.append(("A", "MAP", b2, 27, 8, 1))
    walk("U4 L18 D6")
    steps.append(("DOWN", "MAP", b2, 9, 14, 1))
    walk("R6 U2 R3")
    steps.append(("RIGHT", "MAP", b1, 17, 16, 0))
    walk("D1 L1 D3 L1 D5 R7 U4 L1")
    steps.append(("LEFT", "MAP", f1, 21, 32, 0))
    walk("U4 R12 D3 R3 U7 L2 U1 L1 U8 L1 U10 R7")
    steps.append(("DOWN", "MAP", CITY, 18, 28, 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--blocked", action="store_true", help="Expect to remain below the falls")
    parser.add_argument("--no-badge", action="store_true")
    parser.add_argument("--no-hm", action="store_true")
    parser.add_argument("--victory-road", action="store_true", help="Continue from the summit to Victory Road and exit")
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
    if args.victory_road:
        steps.pop()
        steps.extend(("UP", "POS", CITY, 20, y, int(y >= 56)) for y in range(58, 43, -1))
        steps.extend(("LEFT", "POS", CITY, x, 44, 0) for x in (19, 18))
        steps.extend(("UP", "POS", CITY, 18, y, 0) for y in (43, 42))
        steps.append(("UP", "MAP", "MAP_HOENN_VICTORY_ROAD_1F", 15, 40, 0))
        cross_victory_road(steps)
    driver.instrument(build, steps, (CITY, 20, 69), source=build)
    path = build / "src/main.c"
    src = driver.replace_once(path.read_text(), "20, 69, 0, 1}", "20, 69, 1, 1}")
    src = src.replace("DPAD_A,", "A_BUTTON,")
    src = driver.replace_once(src, "if (step->surfing && !surf)", """if (step->keys == A_BUTTON && !arrived)
        gPilotKeys = step->x == 27 && sCoastFrames == 1 ? DPAD_UP : (sCoastFrames % 16 == 1 ? A_BUTTON : 0);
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
    expected = (2, 1) if blocked else (len(steps) + 1, 0)
    final = [18, 28, 0] if args.victory_road and not blocked else [20, 68, 1]
    if (int.from_bytes(row[:2], "little"), row[7]) != expected or list(row[4:7]) != final:
        raise RuntimeError((list(row[:8]), steps[int.from_bytes(row[:2], "little")-1]))
    print("PASS", "blocked" if blocked else "Victory Road" if args.victory_road else "climb and descent", list(row[:8]))


if __name__ == "__main__":
    main()
