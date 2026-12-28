"""Enter all six roadside homes, speak to each host and return to the original tile."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

DOORS = [
    ('ROUTE26', 24, 12, 'HOUSE1'),
    ('ROUTE26', 9, 32, 'HOUSE2'),
    ('ROUTE27', 40, 22, 'HOUSE'),
    ('ROUTE28', 20, 10, 'HOUSE'),
    ('LAKE_OF_RAGE', 15, 5, 'HOUSE1'),
    ('LAKE_OF_RAGE', 39, 42, 'HOUSE2'),
]


def visit(entry, baseline):
    area, x, y, house = entry
    outside = 'MAP_JOHTO_' + area
    room = outside + '_' + house
    if baseline:
        return [(outside, x, y)]
    return [(outside, x, y), *(('UP', room, 4, h) for h in range(8, 4, -1)),
            *(('DOWN', room, 4, h) for h in range(6, 9)), ('DOWN', outside, x, y)]


TALK = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 5 && sCoastFrames < 320)
    {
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
    out = build/('homes-before' if args.baseline else 'homes-ptbr' if args.ptbr else 'homes')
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
