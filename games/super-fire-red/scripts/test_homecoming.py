"""Run prepared mGBA fixtures for the joint lab reports and the Hall of Fame dedication, including a native save reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

ELM = ('MAP_JOHTO_NEW_BARK_TOWN_LAB', 3, 11)
BIRCH = ('MAP_HOENN_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB', 9, 9)
HALL = ('MAP_HOENN_EVER_GRANDE_CITY_HALL_OF_FAME', 7, 5)
# Either order, light dedication and reload, sea dedication, two refusals,
# before and after broadcast, dedications retained, hints and both labs locked.
SCENES = (ELM, BIRCH, BIRCH, ELM, HALL, HALL, HALL, HALL, HALL, HALL,
          ELM, BIRCH, HALL, HALL, ELM, BIRCH, ELM, BIRCH)
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 1150)
    {
        // Talk before Birch's assistant leaves the starting tile.
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180) gPilotShot = 20;
        if (sCoastFrames == 230)
            gPilotKeys = (gPilotCase == 7 || gPilotCase == 8) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 390) gPilotKeys = gPilotCase == 8 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 550) gPilotShot = 21;
        if (!field && sCoastFrames >= 560 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    {
        static const u8 initial[] = {0,0,1,2,3,0,3,3,0,0,4,5,1,2,1,2,0,0};
        VarSet(VAR_REGIONAL_REPORTS, initial[gPilotCase-1]);
        VarSet(VAR_HOENN_STORY, (gPilotCase == 9 || gPilotCase > 16) ? 18 : 19);
        VarSet(VAR_JOHTO_STORY, 3);
        VarSet(VAR_0x402D, 3);
        VarSet(VAR_0x402F, 3);
        VarSet(VAR_0x40FC, 4);
        VarSet(VAR_0x40FD, 3);
        FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
        FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        FlagSet(FLAG_GOT_JOHTO_AIDE_POTION);
        FlagSet(FLAG_GOT_JOHTO_AIDE_BALLS);
        FlagSet(FLAG_SYS_GAME_CLEAR);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""
CHECK = """
            static const u8 expected[] = {1,2,3,3,4,4,5,3,0,0,4,5,1,2,1,2,0,0};
            gPilotResult[8] = VarGet(VAR_REGIONAL_REPORTS);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                VarGet(VAR_JOHTO_STORY) != 3 ||
                VarGet(VAR_HOENN_STORY) != ((gPilotCase == 9 || gPilotCase > 16) ? 18 : 19))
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
    out = build / ('story83pt' if args.ptbr else 'story83en')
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
