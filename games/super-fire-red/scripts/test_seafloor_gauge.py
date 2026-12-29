"""Check the Seafloor gauge and museum signs at prepared positions in mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1) {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 150) {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (!field && sCoastFrames >= 180 && sCoastFrames % 60 == 0)
            gPilotKeys = gPilotCase == 3 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 295) gPilotShot = 22;
        if (sCoastFrames <= 540 || !field) return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('gauge-pt' if args.ptbr else 'gauge-en')
    out.mkdir(exist_ok=True)
    gauge = ('MAP_HOENN_SEAFLOOR_CAVERN_ROOM8', 4, 8)
    museum = 'MAP_HOENN_LILYCOVE_CITY_LILYCOVE_MUSEUM_'
    paths = [[p, ('UP', *p)] for p in [gauge]*4 + [(museum+'1F', 15, 13), (museum+'2F', 11, 3)]]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    marker = '            gPilotResult[0] = sCoastIndex;'
    states = 'static const u8 pressureStates[] = {9, 10, 10, 11, 11, 11};\n'
    hook = states + driver.replace_once(hook, marker,
        '            if (VarGet(VAR_HOENN_STORY) != pressureStates[gPilotCase-1]) gPilotResult[7] = 12;\n' + marker)
    setup = '#include "game_settings.h"\n' + states + driver.SETUP
    config = '    VarSet(VAR_HOENN_STORY, pressureStates[gPilotCase-1]);\n'
    config += '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n' + config)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    for left, right, shot in [(2, 3, 21), (5, 6, 20)]:
        first = out / f'sea-case{left}-step{shot}.png'
        second = out / f'sea-case{right}-step{shot}.png'
        if first.read_bytes() == second.read_bytes():
            raise AssertionError(f'Expected distinct views for cases {left} and {right}')


if __name__ == '__main__':
    main()
