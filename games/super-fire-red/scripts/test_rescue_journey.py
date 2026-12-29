"""Rescue a ship from Olivine and claim the reward in Mossdeep in one mGBA run."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_ports import LILY
from test_hoenn_space_center import CITY, plan
from test_johto_towers import DOORS, climb
from test_victory_road import run_paths
from test_whirl import KEYS


def journey():
    path, keeper = climb(*DOORS[2])

    def walk(route, surfing=0):
        for token in route.split():
            key, dx, dy = KEYS[token[0]]
            for _ in range(int(token[1:])):
                _, room, x, y, *_ = path[-1]
                path.append((key, room, x + dx, y + dy, surfing))

    walk('L3 D5 L4 U9')
    boarding = len(path)
    path.append(('RIGHT', LILY + '_HARBOR', 8, 11))
    walk('D1 R3 D2')
    path.append(('DOWN', LILY, 12, 33))
    walk('L4 U6 R25 D6 R2 U1 R29')
    walk('R8 U4 R1 U4 R1 U2 R1 U4 R2 U1 R2', 1)
    path.append(('RIGHT', 'MAP_HOENN_ROUTE124', 0, 27, 1))
    walk('R59 D1 R5 D1 R2 D2 R2 D4 R2 D2 R1 D5 R4 D2 R2 D1 R2 D1', 1)
    path.append(('RIGHT', CITY, 0, 6, 1))
    walk('R10', 1)
    walk('R1 D5 R1 D2 R1 D2 R1 D5 R1 D2 R3 D2 R3 D2 R7 D3 R5 U3 R16 D1 R3 D1 R1 D1 R5 U3 R6 U10')
    assert path[-1][1:4] == (CITY, 64, 16)
    for key, _, room, x, y, surf in plan():
        path.append((key, room, x, y, surf))
        if room.endswith('_2F') and (x, y) == (10, 3):
            break
    scientist = len(path)
    path.append(('RIGHT', room, 11, 3))
    return path, keeper, boarding, scientist


PREP = """
    VarSet(VAR_0x402F, 3);
    VarSet(VAR_HOENN_STORY, 17);
    VarSet(VAR_0x40F8, 3);
    VarSet(VAR_0x40FC, 2);
    FlagSet(FLAG_0x8F9);
    FlagSet(FLAG_SYS_GAME_CLEAR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
"""

INPUT = """
    if (arrived && group == MAP_GROUP(MAP_HOENN_LILYCOVE_CITY) && map == MAP_NUM(MAP_HOENN_LILYCOVE_CITY)
        && x == 35 && y == 32 && sCoastFrames == 25)
        gPilotShot = 83;
    if (sCoastIndex == KEEPER || sCoastIndex == SCIENTIST || sCoastIndex == BOARDING)
    {
        if (sCoastFrames == 1) gPilotKeys = sCoastIndex == BOARDING ? DPAD_RIGHT : DPAD_UP;
        if (sCoastFrames == 30) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200)
            gPilotShot = sCoastIndex == KEEPER ? 80 : sCoastIndex == SCIENTIST ? 81 : 82;
        if (sCoastIndex == BOARDING)
        {
            if (sCoastFrames >= 220 && !field && sCoastFrames % 15 == 0) gPilotKeys = A_BUTTON;
            if (!arrived || !field) return;
        }
        else
        {
            if (sCoastFrames == 220) gPilotKeys = A_BUTTON;
            if (sCoastFrames > 460 && !field && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
            if (sCoastFrames < 950) return;
            if (VarGet(VAR_0x40FC) != (sCoastIndex == KEEPER ? 3 : 4))
                gPilotResult[7] = 4;
            if (sCoastIndex == SCIENTIST && BagGetQuantityByItemId(ITEM_MAX_ELIXIR) != 1)
                gPilotResult[7] = 5;
        }
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument("--language",choices=("en","ptbr"),default="ptbr")
    parser.add_argument("--long-name",action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'rescue'
    out.mkdir(exist_ok=True)
    path, keeper, boarding, scientist = journey()
    inputs = INPUT.replace('KEEPER', str(keeper)).replace('BOARDING', str(boarding)).replace('SCIENTIST', str(scientist))
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, inputs + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP + '}\n'
    if args.language == "en":
        setup = driver.replace_once(setup, "GAME_LANGUAGE_PTBR", "GAME_LANGUAGE_EN")
    if args.long_name:
        hook = driver.replace_once(hook, '_("TEST")', '_("WWWWWWW")')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True)
    print('PASS continuous rescue', len(path)-1, 'steps including ferry, Surf and reward')


if __name__ == '__main__':
    main()

