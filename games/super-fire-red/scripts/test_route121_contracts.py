"""Test the Route 121 contract desk on isolated mGBA saves."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

# Route 121 resident at (29,14), facing north from the tile below.
DESK = ('MAP_HOENN_ROUTE121', 29, 15)
# Alpha, raid, decline, cancel, prize, reload, raid prize, keep, locked, repeat.
INITIAL = (0, 0, 0, 1, 3, 0, 4, 2, 0, 0, 3, 4, 0, 0, 3, 4)
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 1000)
    {
        if (sCoastFrames == 45)
            gPilotKeys = DPAD_UP;
        if (sCoastFrames == 75) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 210) gPilotShot = 20;
        if (sCoastFrames == 230)
            gPilotKeys = (gPilotCase == 2 || gPilotCase == 3 || gPilotCase == 6 || gPilotCase == 8) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 376) gPilotShot = 22;
        if (sCoastFrames == 390)
            gPilotKeys = (gPilotCase == 3 || gPilotCase == 6) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 550) gPilotShot = 21;
        if (!field && sCoastFrames >= 560 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    {
        static const u8 initial[] = {STATES};
        VarSet(VAR_ROUTE121_CONTRACT, initial[gPilotCase-1]);
        if (gPilotCase == 11 || gPilotCase == 13) FlagSet(FLAG_CONTRACT_JOHTO);
        if (gPilotCase == 12 || gPilotCase == 14) FlagSet(FLAG_CONTRACT_KANTO);
        if (gPilotCase >= 15)
        {
            u16 i;
            for (i = 0; i < BAG_ITEMS_COUNT; i++)
                gSaveBlock1Ptr->bagPocket_Items[i].itemId = ITEM_POTION;
        }
        if (gPilotCase != 9) FlagSet(FLAG_SYS_GAME_CLEAR);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
""".replace("STATES", ",".join(map(str, INITIAL)))
CHECK = """
            static const u8 expected[] = {1,2,0,0,0,0,0,2,0,1,0,0,1,1,3,4};
            gPilotResult[8] = VarGet(VAR_ROUTE121_CONTRACT);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_SUPER_POTION);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != ((gPilotCase == 5 || gPilotCase == 6 || gPilotCase == 11) ? 1 : 0) ||
                BagGetQuantityByItemId(ITEM_HYPER_POTION) != (gPilotCase == 7 || gPilotCase == 12) ||
                FlagGet(FLAG_CONTRACT_JOHTO) != (gPilotCase == 5 || gPilotCase == 6 || gPilotCase == 7 || gPilotCase == 13) ||
                FlagGet(FLAG_CONTRACT_KANTO) != (gPilotCase == 11 || gPilotCase == 14))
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
    out = build / ('contracts82pt' if args.ptbr else 'contracts82en')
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
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[DESK] for _ in INITIAL])


if __name__ == '__main__':
    main()
