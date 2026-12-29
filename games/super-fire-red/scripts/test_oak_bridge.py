"""Exercise the Oak aide and Olivine travel information in a disposable mGBA build."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

AIDE = ('MAP_ROUTE15_WEST_ENTRANCE_2F', 5, 6)
PORT = ('MAP_JOHTO_OLIVINE_CITY_PORT_INSIDE', 5, 4)
BEACH = ('MAP_JOHTO_OLIVINE_CITY', 32, 46)
NOTICE = ('MAP_JOHTO_OLIVINE_CITY_PORT_INSIDE', 9, 4)
CASES = [AIDE] * 6 + [PORT, BEACH, BEACH, NOTICE]

SETUP = """
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    if (gPilotCase <= 6)
    {
        u16 i;
        FlagSet(FLAG_EXP_SHARE_UNLOCKED);
        AddBagItem(ITEM_EXP_SHARE, 1);
        if (gPilotCase == 4 || gPilotCase == 5)
            FlagSet(FLAG_EXP_SHARE_DISABLED);
        for (i = 1; i <= (gPilotCase == 1 ? 49 : 50); i++)
        {
            u16 species = i == 50 ? 152 : i;
            GetSetPokedexFlag(species, FLAG_SET_SEEN);
            GetSetPokedexFlag(species, FLAG_SET_CAUGHT);
        }
        if (gPilotCase == 2)
            for (i = 0; i < BAG_ITEMS_COUNT; i++)
                gSaveBlock1Ptr->bagPocket_Items[i].itemId = ITEM_POTION;
    }
    if (gPilotCase >= 8)
    {
        FlagSet(FLAG_SYS_GAME_CLEAR);
        VarSet(VAR_0x40FC, gPilotCase == 9 ? 3 : 2);
        VarSet(VAR_0x40F8, 3);
    }
"""
INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 130)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (!field && sCoastFrames >= 160 && sCoastFrames % 18 == 0)
            gPilotKeys = (gPilotCase == 3 || gPilotCase == 9) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames <= 680 || !field) return;
    }
"""
CHECK = """
            if (gPilotCase <= 6)
            {
                bool8 won = gPilotCase >= 4;
                if (BagGetQuantityByItemId(ITEM_LUCKY_EGG) != won ||
                    FlagGet(FLAG_GOT_EXP_SHARE_FROM_OAKS_AIDE) != won)
                    gPilotResult[7] = 10;
                if (BagGetQuantityByItemId(ITEM_EXP_SHARE) != 1 ||
                    FlagGet(FLAG_EXP_SHARE_DISABLED) != won ||
                    !FlagGet(FLAG_EXP_SHARE_UNLOCKED))
                    gPilotResult[7] = 11;
                if (gPilotCase == 2 && CheckBagHasSpace(ITEM_LUCKY_EGG, 1))
                    gPilotResult[7] = 12;
                if (gPilotCase == 5)
                {
                    SaveMapView();
                    if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                        gPilotResult[7] = 13;
                }
            }
            else if (VarGet(VAR_0x40FC) != (gPilotCase == 7 ? 0 : gPilotCase == 9 ? 3 : 2))
                gPilotResult[7] = 14;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled build')
    out = build / ('bridge-pt' if args.ptbr else 'bridge-en')
    out.mkdir(exist_ok=True)
    paths = [[p, ('RIGHT' if p == BEACH else 'UP', *p)] for p in CASES]
    hook = '#include "save.h"\n#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, INPUT + marker)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, CHECK + marker)
    setup = '#include "pokedex.h"\n#include "game_settings.h"\n#include "item.h"\n' + driver.SETUP
    extra = SETUP + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else '')
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n' + extra)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
