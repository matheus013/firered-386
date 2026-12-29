"""Check the joint Goldenrod/Mossdeep bulletin and a reload after the prize."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_dragon_broadcast import HOST
from test_hoenn_beacon import BOOT
from test_sky_relay import LAB
from test_victory_road import run_paths

SCENES = (HOST, LAB, LAB, HOST, HOST, HOST, LAB, HOST, LAB, HOST)
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 800)
    {
        if (sCoastFrames == 50)
            gPilotKeys = gPilotCase == 2 || gPilotCase == 3 || gPilotCase == 7 || gPilotCase == 9 ? DPAD_UP : DPAD_RIGHT;
        if (sCoastFrames == 75)
            gPilotKeys = A_BUTTON;
        if (sCoastFrames == 225) gPilotShot = 20;
        if (sCoastFrames == 240 && (gPilotCase == 5 || gPilotCase == 10)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 340) gPilotShot = 21;
        if (!field && sCoastFrames >= 360 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x402F, gPilotCase == 7 ? 1 : 3);
    VarSet(VAR_HOENN_STORY, gPilotCase == 8 ? 16 : 17);
    VarSet(VAR_0x40FC, gPilotCase == 9 ? 2 : gPilotCase == 3 || gPilotCase == 4 || gPilotCase == 5 || gPilotCase == 10);
    FlagSet(FLAG_0x8F9);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    if (gPilotCase == 10)
    {
        int i;
        for (i = 0; i < BAG_ITEMS_COUNT; ++i)
            gSaveBlock1Ptr->bagPocket_Items[i].itemId = ITEM_POTION;
    }
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
CHECK = """
            static const u8 states[] = {0,1,1,1,2,2,0,0,2,1};
            gPilotResult[8] = VarGet(VAR_0x40FC);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_PP_MAX);
            if (gPilotResult[8] != states[gPilotCase-1] || gPilotResult[9] != (gPilotCase == 5 || gPilotCase == 6))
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
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / ('story71pre' if args.before else 'story71pt' if args.ptbr else 'story71en')
    out.mkdir(exist_ok=True)
    hook = '#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    if not args.before:
        hook = driver.replace_once(hook, marker, CHECK + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, TALK + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[start] for start in (SCENES[:2] if args.before else SCENES)])


if __name__ == '__main__':
    main()
