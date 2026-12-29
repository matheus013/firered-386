"""Check the DJ's request, the elder's choice and a save after receiving the Dragon Fang."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

SHRINE = ('MAP_JOHTO_DRAGONS_DEN_SHRINE', 6, 9)
HOST = ('MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_5F', 12, 5)

INTERACT = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 640)
    {
        if (sCoastFrames == 101)
            gPilotKeys = gPilotCase == 1 || gPilotCase >= 10 || (gPilotCase >= 4 && gPilotCase <= 6) ? DPAD_UP : DPAD_RIGHT;
        if (sCoastFrames == 125)
            gPilotKeys = A_BUTTON;
        if (sCoastFrames == 290)
            gPilotShot = 81;
        if (!field && sCoastFrames >= 310 && sCoastFrames % 12 == 0)
            gPilotKeys = (gPilotCase == 4 || gPilotCase == 11) ? B_BUTTON : A_BUTTON;
        return;
    }
"""
CHECK = """
            static const u8 states[] = {0, 0, 1, 1, 2, 2, 3, 3, 1, 2, 1};
            gPilotResult[8] = VarGet(VAR_0x402F);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_DRAGON_FANG);
            if (gPilotResult[8] != states[gPilotCase-1] || gPilotResult[9] != (gPilotCase == 5 || gPilotCase == 6 || gPilotCase == 10))
                gPilotResult[7] = 15;
            if (FlagGet(FLAG_0x14B) != (gPilotCase == 4 || gPilotCase == 11))
                gPilotResult[7] = 16;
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
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build / ('elder-pre' if args.baseline else 'elder-pt' if args.ptbr else 'elder-en')
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build, out, [[SHRINE], [HOST]])
        return
    hook = '#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, CHECK + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, INTERACT + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', """
    WarpIntoMap();
    GameSettings_SetLanguage(TEST_LANGUAGE);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    VarSet(VAR_0x402D, 3);
    if ((gPilotCase >= 4 && gPilotCase <= 5) || gPilotCase == 9) VarSet(VAR_0x402F, 1);
    if (gPilotCase >= 10) { VarSet(VAR_0x402F, 1); FlagSet(FLAG_0x14B); }
    if (gPilotCase == 7) VarSet(VAR_0x402F, 2);
    if (gPilotCase == 8) VarSet(VAR_0x402F, 3);
""".replace('TEST_LANGUAGE', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN'))
    setup = setup.rstrip().removesuffix('}') + """
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    if (gPilotCase == 2) FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
}
"""
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[m] for m in (SHRINE, HOST, HOST, SHRINE, SHRINE, SHRINE, HOST, HOST, HOST, SHRINE, SHRINE)])


if __name__ == '__main__':
    main()
