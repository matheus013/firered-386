"""Follow the Mystery Egg study across three regions using the regular ferries."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_mystery_egg import HOST
from test_mystery_hatch import append_hatch
from test_victory_road import run_paths
from test_whirl import KEYS


def study():
    path = [HOST]
    stops = {'HOST': 1}

    def walk(route):
        room, x, y = path[-1] if len(path) == 1 else path[-1][1:]
        for leg in route.split():
            key, dx, dy = KEYS[leg[0]]
            for _ in range(int(leg[1:])):
                x, y = x + dx, y + dy
                path.append((key, room, x, y))

    def enter_elm():
        path.append(('UP', 'MAP_JOHTO_NEW_BARK_TOWN_LAB', 6, 12))
        walk('U8')

    walk('D3')
    path.append(('DOWN', 'MAP_JOHTO_ROUTE30', 35, 5))
    walk('D16 L2 D16 L2 D8 L5 D4 R3 D4 L3 D4')
    path.append(('DOWN', 'MAP_JOHTO_CHERRYGROVE_CITY', 35, 0))
    walk('D10 R5 D1 R24')
    path.append(('RIGHT', 'MAP_JOHTO_ROUTE29', 0, 17))
    walk('R4 D2 R9 U2 R8 U2 R4 U1 R3 D2 R6 D1 R6 D5 R3 D4 R18 U3 R2 U2 R4 U2 R2')
    town = 'MAP_JOHTO_NEW_BARK_TOWN'
    path.append(('RIGHT', town, 0, 14))
    walk('R9 U1 R1 U3')
    enter_elm()
    stops['ELM'] = len(path)
    walk('D8')
    path.append(('DOWN', town, 10, 10))
    walk('D3 R14')
    stops['JOHTO'] = len(path)
    port = ('UP', 'MAP_VERMILION_CITY', 23, 32)
    path.append(port)
    walk('U2')
    stops['OUT'] = len(path)
    village = 'MAP_HOENN_LITTLEROOT_TOWN'
    path.append(('LEFT', village, 11, 14))
    walk('D3 L4')
    path.append(('UP', village + '_PROFESSOR_BIRCHS_LAB', 6, 12))
    walk('U7')
    stops['BIRCH'] = len(path)
    walk('D7')
    path.append(('DOWN', village, 7, 17))
    walk('R4 U3 L1')
    stops['HOENN'] = len(path)
    path.append(port)
    walk('U2')
    stops['BACK'] = len(path)
    path.append(('LEFT', town, 24, 13))
    walk('L14 U3')
    enter_elm()
    return path, stops


ACTIONS = """
    if (sCoastIndex == @HOST || sCoastIndex == @ELM || sCoastIndex == @BIRCH)
    {
        if (sCoastFrames == 50) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 75 || sCoastFrames == 240) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 225) gPilotShot = sCoastIndex == @HOST ? 71 : sCoastIndex == @ELM ? 72 : 73;
        if (sCoastFrames < 950)
        {
            if (!field && sCoastFrames >= 480 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
            return;
        }
        if (VarGet(VAR_0x40FE) != (sCoastIndex == @HOST ? 1 : sCoastIndex == @ELM ? 2 : 3))
            gPilotResult[7] = 12;
    }
    if (!arrived && (sCoastIndex == @JOHTO || sCoastIndex == @OUT || sCoastIndex == @HOENN || sCoastIndex == @BACK))
    {
        bool8 atPort = sCoastIndex == @OUT || sCoastIndex == @BACK;
        if (sCoastFrames == 30) gPilotKeys = atPort ? DPAD_LEFT : DPAD_UP;
        if (sCoastFrames == 55) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 235 && sCoastIndex == @BACK) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 275 || (sCoastFrames > 350 && sCoastFrames % 15 == 0)) gPilotKeys = A_BUTTON;
        return;
    }
"""
PREP = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagSet(FLAG_SYS_B_DASH);
    VarSet(VAR_JOHTO_STORY, 3);
    VarSet(VAR_HOENN_STORY, 4);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / 'study'
    out.mkdir(exist_ok=True)
    path, stops = study()
    actions = ACTIONS
    for name, index in stops.items():
        actions = actions.replace('@' + name, str(index))
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, actions + anchor)
    hook = append_hatch(path, hook)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True, timeout=480)
    result = bytes.fromhex(re.search(r'stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    if not 2560 <= int.from_bytes(result[22:24], 'little') <= 2816:
        raise AssertionError('Missing or unexpected egg step count')
    print('PASS study, four crossings and hatch after', int.from_bytes(result[22:24], 'little'), 'egg steps')


if __name__ == '__main__':
    main()
