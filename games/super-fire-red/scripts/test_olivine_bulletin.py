"""Run prepared mGBA fixtures for the Olivine signal, including a native save reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

GUIDE = ('MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE_1F', 3, 8)
LOOKOUT = ('MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE_2F', 10, 7)
KEEPER = ('MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE_3F', 6, 6)
# Offer, clue, two wrong replies, success, reload, clue again, locked
# before Slateport or before restoring Ampharos, early visit, report,
# no double reward on the top floor, and pending reward after a full bag.
SCENES = (GUIDE, LOOKOUT, KEEPER, KEEPER, KEEPER, KEEPER, LOOKOUT,
          GUIDE, GUIDE, KEEPER, GUIDE, KEEPER, KEEPER)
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
            gPilotKeys = (gPilotCase == 4 || gPilotCase == 5) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 390 && (gPilotCase == 1 || gPilotCase == 5)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 390 && gPilotCase == 4) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 550) gPilotShot = 21;
        if (!field && sCoastFrames >= 560 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    {
        static const u8 initial[] = {0,1,2,2,2,0,2,0,0,1,4,4,3};
        VarSet(VAR_OLIVINE_BULLETIN, initial[gPilotCase-1]);
        VarSet(VAR_SLATEPORT_BULLETIN, gPilotCase == 8 ? 5 : 6);
        VarSet(VAR_0x40F8, gPilotCase == 9 ? 1 : 3);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""
CHECK = """
            static const u8 expected[] = {1,2,2,2,4,4,2,0,0,1,4,4,4};
            gPilotResult[8] = VarGet(VAR_OLIVINE_BULLETIN);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_FULL_HEAL);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != ((gPilotCase == 5 || gPilotCase == 6 || gPilotCase == 13) ? 2 : 0))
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
    out = build / ('olivine80pt' if args.ptbr else 'olivine80en')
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
        run_paths(build, out, [[start] for start in SCENES])


if __name__ == '__main__':
    main()
