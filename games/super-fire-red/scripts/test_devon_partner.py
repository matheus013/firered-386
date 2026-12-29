"""Paired workstation puzzle on prepared mGBA saves. Walk each tile with buttons."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_hoenn_beacon import BOOT

LAB = 'MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_2F'
DESK = (LAB, 4, 7)


def walk(x, y, keys):
    path = [(LAB, x, y)]
    for key in keys:
        name, dx, dy = dict(L=('LEFT', -1, 0), R=('RIGHT', 1, 0),
                            U=('UP', 0, -1), D=('DOWN', 0, 1))[key]
        x += dx
        y += dy
        path.append((name, LAB, x, y))
    return path


PREP = """
    {
        static const u8 initial[] = {0, 1, 1, 1, 4, 5, 2, 0, 1, 3};
        if (gPilotCase != 8)
            FlagSet(FLAG_SYS_GAME_CLEAR);
        VarSet(VAR_DEVON_PARTNER_TEST, initial[gPilotCase-1]);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
        if (gPilotCase == 3)
            CreateMon(&gPlayerParty[0], SPECIES_DITTO, 50, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    }
"""
TALK = """
    if (gPilotCase == 1 || (gPilotCase >= 5 && gPilotCase <= 8) || gPilotCase == 10)
    {
        if (sCoastFrames == 1 && !field)
        {
            sCoastFrames = 0;
            return;
        }
        if (sCoastFrames < 950)
        {
            if (sCoastFrames == 48) gPilotKeys = DPAD_UP;
            if (sCoastFrames == 74) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 210) gPilotShot = 41;
            if (sCoastFrames == 230) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 410) gPilotKeys = gPilotCase == 10 ? B_BUTTON : A_BUTTON;
            if (sCoastFrames == 490) gPilotShot = 42;
            if (sCoastFrames > 500 && sCoastFrames % 12 == 0 && !field) gPilotKeys = B_BUTTON;
            return;
        }
    }
"""
CHECK = """
            static const u8 expected[] = {1, 4, 4, 1, 5, 5, 1, 0, 2, 3};
            gPilotResult[8] = VarGet(VAR_DEVON_PARTNER_TEST);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_RARE_CANDY);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != (gPilotCase == 5 || gPilotCase == 6))
                gPilotResult[7] = 15;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 10;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / ('devon83pt' if args.ptbr else 'devon83en')
    out.mkdir(exist_ok=True)
    hook = '#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, CHECK + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, TALK + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    full = walk(4, 7, 'D' + 'R'*11 + 'L'*5)
    paths = [[DESK], full, full, walk(7, 8, 'L'), [DESK], [DESK], [DESK], [DESK],
             walk(5, 7, 'DR'), [DESK]]
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
