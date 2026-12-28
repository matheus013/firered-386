"""Enter both Route 5 service branches, decline and return via the center mat."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

DOORS = [('MAP_JOHTO_ROUTE34', 33, 32), ('MAP_HOENN_ROUTE117', 51, 6)]


def visit(start, side_x):
    room = start[0] + '_DAY_CARE'
    path = [start, ('UP', room, 4, 7), ('UP', room, 4, 6), ('UP', room, 4, 5),
            ('DOWN', room, 4, 6), ('DOWN', room, 4, 7)]
    if side_x != 4:
        path.append(('LEFT' if side_x == 3 else 'RIGHT', room, side_x, 7))
        path.append(('RIGHT' if side_x == 3 else 'LEFT', room, 4, 7))
    return path + [('DOWN', *start)]


TALK = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 4 && sCoastFrames < 660)
    {
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180 || sCoastFrames == 410)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sCoastFrames == 180 ? 21 : 22;
        }
        if (sCoastFrames == 205) gPilotKeys = A_BUTTON;
        if (sCoastFrames >= 430 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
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
    out = build/('care-pre' if args.baseline else 'care-pt' if args.ptbr else 'care')
    out.mkdir(exist_ok=True)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, TALK + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', """    WarpIntoMap();
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;""")
    setup = setup.replace("LANGUAGE_TEST", "GAME_LANGUAGE_PTBR" if args.ptbr else "GAME_LANGUAGE_EN")
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        paths = [[d] for d in DOORS] if args.baseline else [visit(d, x) for x in (4,3,5) for d in DOORS]
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
