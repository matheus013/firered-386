"""Verify meteor scan, persistent Aurora Ticket, and a separate round trip on the Seagallop."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_hoenn_beacon import BOOT

LAB = ('MAP_HOENN_MOSSDEEP_CITY_SPACE_CENTER_1F', 6, 5)
PORT = ('MAP_VERMILION_CITY', 24, 32)
HARBOR = ('MAP_BIRTH_ISLAND_HARBOR', 8, 5)
RETURN = ('MAP_VERMILION_CITY', 23, 32)
KEYS = """
    if (sCoastIndex == sStops[gPilotCase-1]+1 && gPilotCase != 7 && sCoastFrames < 1160)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 145) gPilotShot = 21;
        if (sCoastFrames == 180) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 275) gPilotShot = 22;
        if (sCoastFrames == 310) gPilotKeys = gPilotCase == 5 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames == 420) gPilotShot = 23;
        if (sCoastFrames >= 445 && sCoastFrames % 15 == 0) gPilotKeys = B_BUTTON;
        return;
    }
    if (gPilotCase == 7 && sCoastIndex > sStops[6] && !arrived)
    {
        bool8 outbound = sCoastIndex == sStops[6] + 1;
        if (sCoastFrames == 1) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 155) gPilotShot = outbound ? 21 : 26;
        if (outbound)
        {
            if (sCoastFrames == 170 || sCoastFrames == 330) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 300) gPilotShot = 22;
            if (sCoastFrames == 480) gPilotKeys = DPAD_DOWN;
            if (sCoastFrames == 505) gPilotShot = 23;
            if (sCoastFrames == 540) gPilotKeys = A_BUTTON;
        }
        else if (sCoastFrames == 180) gPilotKeys = A_BUTTON;
        if (!field && sCoastFrames > (outbound ? 590 : 220) && sCoastFrames % 16 == 0) gPilotKeys = A_BUTTON;
        return;
    }
"""
CHECK = """
            u8 expected = gPilotCase >= 4;
            gPilotResult[8] = BagGetQuantityByItemId(ITEM_AURORA_TICKET);
            gPilotResult[9] = FlagGet(FLAG_ENABLE_SHIP_BIRTH_ISLAND);
            if (gPilotResult[8] != expected || gPilotResult[9] != expected)
                gPilotResult[7] = 9;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 10;
            }
"""
CONFIG = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    VarSet(VAR_HOENN_STORY, gPilotCase == 1 ? 16 : 17);
    VarSet(VAR_MAP_SCENE_VERMILION_CITY, 3);
    VarSet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, gPilotCase == 2 ? 4 : 5);
    if (gPilotCase == 4 || gPilotCase == 7) AddBagItem(ITEM_AURORA_TICKET, 1);
    if (gPilotCase == 7) FlagSet(FLAG_ENABLE_SHIP_BIRTH_ISLAND);
    WarpIntoMap();
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('ticket-pt' if args.ptbr else 'ticket')
    out.mkdir(exist_ok=True)
    # Missing ship log, missing Rainbow Pass, decline, legacy ticket, accept, reload.
    paths = [[LAB, ('UP', *LAB)] for _ in range(6)]
    paths.append([PORT, ('DOWN', *HARBOR), ('DOWN', *RETURN)])
    includes = '#include "event_data.h"\n#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = includes + driver.replace_once(driver.HOOK, anchor, KEYS+anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, anchor, CHECK+anchor)
    config = CONFIG + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else '')
    setup = '#include "game_settings.h"\n#include "item.h"\n' + driver.replace_once(driver.SETUP, '    WarpIntoMap();', config)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
