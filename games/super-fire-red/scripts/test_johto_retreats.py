"""Verify three secluded Johto entrances by walking inside and back."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

DOORS = [
    ("ROUTE40", 11, 14, "GATE_ROUTE40_TRAINER_HILL_COURTYARD", 7, 8),
    ("ROUTE47", 40, 45, "EMBEDDED_TOWER", 14, 28),
    ("TOHJO_FALLS_CAVERN", 46, 17, "TOHJO_FALLS_GIOVANNI_ROOM", 5, 7),
]


def visit(entry, baseline):
    area, x, y, house, rx, ry = entry
    outside, room = "MAP_JOHTO_" + area, "MAP_JOHTO_" + house
    if baseline:
        return [(outside, x, y)]
    target = 2 if area == "ROUTE40" else ry - 1
    return [(outside, x, y),
            *(("UP", room, rx, h) for h in range(ry, target - 1, -1)),
            *(("DOWN", room, rx, h) for h in range(target + 1, ry + 1)),
            ("DOWN", outside, x, y)]


TALK = """
    if (sCoastIndex == sStops[gPilotCase - 1] + (gPilotCase == 1 ? 8 : 3) && sCoastFrames < 320)
    {
        if (gPilotCase == 1 && sCoastFrames == 1) gPilotKeys = DPAD_RIGHT;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames >= 200 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/('retreats-before' if args.baseline else 'retreats-ptbr' if args.ptbr else 'retreats')
    out.mkdir(exist_ok=True)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, TALK + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', """    WarpIntoMap();
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;""")
    setup = setup.replace("LANGUAGE_TEST", "GAME_LANGUAGE_PTBR" if args.ptbr else "GAME_LANGUAGE_EN")
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [visit(d, args.baseline) for d in DOORS])


if __name__ == '__main__':
    main()
