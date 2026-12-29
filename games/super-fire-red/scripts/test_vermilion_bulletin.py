"""Run prepared mGBA fixtures for the Vermilion rescue and Goldenrod tribute, including a native save reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

SIGN = ('MAP_VERMILION_CITY', 34, 19)
WITNESS = ('MAP_VERMILION_CITY', 17, 10)
RADIO = ('MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_1F', 3, 8)
# Harbor sign, witness, wrong ship, right ship, radio, replay after flash reload,
# cancel, incomplete Olivine, incomplete Slateport, early radio, reminder,
# pending award and completed sign.
SCENES = (SIGN, WITNESS, SIGN, SIGN, RADIO, RADIO, SIGN, SIGN, SIGN, RADIO,
          SIGN, RADIO, SIGN)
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
            gPilotKeys = (gPilotCase == 4 || gPilotCase == 7) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 390 && (gPilotCase == 4 || gPilotCase == 5)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 390 && gPilotCase == 7) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 550) gPilotShot = 21;
        if (!field && sCoastFrames >= 560 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    {
        static const u8 initial[] = {0,1,2,2,3,0,2,0,0,2,3,4,5};
        VarSet(VAR_VERMILION_BULLETIN, initial[gPilotCase-1]);
        VarSet(VAR_SLATEPORT_BULLETIN, gPilotCase == 9 ? 5 : 6);
        VarSet(VAR_OLIVINE_BULLETIN, gPilotCase == 8 ? 3 : 4);
        FlagSet(FLAG_SYS_GAME_CLEAR);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""
CHECK = """
            static const u8 expected[] = {1,2,2,3,5,5,2,0,0,2,3,5,5};
            gPilotResult[8] = VarGet(VAR_VERMILION_BULLETIN);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_PP_MAX);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != ((gPilotCase == 5 || gPilotCase == 6 || gPilotCase == 12) ? 1 : 0))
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
    out = build / ('vermilion80pt' if args.ptbr else 'vermilion80en')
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
