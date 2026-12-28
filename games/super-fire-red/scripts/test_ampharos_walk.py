"""Continuous lighthouse quest in mGBA. Only the initial position is prepared."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_towers import climb, DOORS
from test_victory_road import run_paths
from test_whirl import KEYS

OLIVINE = 'MAP_JOHTO_OLIVINE_CITY'
CIANWOOD = 'MAP_JOHTO_CIANWOOD_CITY'
R40, R41 = 'MAP_JOHTO_ROUTE40', 'MAP_JOHTO_ROUTE41'


def journey():
    tower, top = climb(*DOORS[2])
    # Start outside the tower and visit the keeper before crossing the sea.
    path = tower[:top]
    stops = [len(path)]
    path += tower[top:]
    street = len(path) - 1

    def walk(route, surfing=0):
        for segment in route.split():
            key, dx, dy = KEYS[segment[0]]
            for _ in range(int(segment[1:])):
                _, room, x, y, *_ = path[-1]
                path.append((key, room, x + dx, y + dy, surfing))

    walk('L3 D5 L3 U7 L33')
    path.append(('LEFT', R40, 33, 16))
    walk('L17 D6')
    walk('D10 R2 D10 L4 D12 R2 D16', 1)
    path.append(('DOWN', R41, 41, 0, 1))
    walk('D13 L6 D2 L2 D1 L11 D1 L22', 1)
    path.append(('LEFT', CIANWOOD, 36, 7, 1))
    walk('D6 L1 D2 L2 D1 L5 D19 L1', 1)
    walk('L1 D5 L3')
    assert path[-1][1:4] == (CIANWOOD, 23, 40)
    path.append(('UP', CIANWOOD + '_HOUSE2', 4, 8))
    walk('U3')
    stops.append(len(path))
    reverse = dict(UP='DOWN', DOWN='UP', RIGHT='LEFT', LEFT='RIGHT')
    for step, previous in zip(path[:street:-1], path[-2:street-1:-1]):
        path.append((reverse[step[0]], *previous[1:]))
    path += tower[1:top]
    stops.append(len(path))
    path += tower[top:]
    assert path[-1][1:] == path[0]
    return path, stops


TALK = """
    if (sCoastIndex == FIRST_STOP || sCoastIndex == SECOND_STOP || sCoastIndex == THIRD_STOP)
    {
        u8 state = sCoastIndex == FIRST_STOP ? 1 : sCoastIndex == SECOND_STOP ? 2 : 3;
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 28) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200) gPilotShot = 80 + state;
        if (sCoastFrames >= 220 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames < 450) return;
        if (VarGet(VAR_0x40F8) != state) gPilotResult[7] = 4;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / 'ampharos-walk'
    out.mkdir(exist_ok=True)
    path, stops = journey()
    print(len(path)-1, stops)
    talk = TALK
    for name, stop in zip(('FIRST_STOP', 'SECOND_STOP', 'THIRD_STOP'), stops):
        talk = talk.replace(name, str(stop))
    hook_shot = '    if (sCoastIndex == 176 && arrived && sCoastFrames == 25) gPilotShot = 85;\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, hook_shot + talk + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', '''    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True)


if __name__ == '__main__':
    main()
