"""Exercise the Mahogany relay with staged interactions and real save reloads."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_blackthorn_save import SAVE
from test_interior_save import BOOT
from test_victory_road import run_paths

PANEL = ('MAP_JOHTO_ROCKET_HIDEOUT_B1F', 47, 2)
TECH = ('MAP_JOHTO_ROCKET_HIDEOUT_B3F', 28, 18)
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
            gPilotKeys = gPilotCase <= 2 ? DPAD_UP : gPilotCase <= 6 ? DPAD_LEFT : DPAD_RIGHT;
        if (sCoastFrames == 125)
            gPilotKeys = A_BUTTON;
        if (sCoastFrames == 290)
            gPilotShot = 81;
        if (!field && sCoastFrames >= 310 && sCoastFrames % 12 == 0)
            gPilotKeys = gPilotCase == 5 ? B_BUTTON : A_BUTTON;
        return;
    }
"""
CHECK = """
            static const u8 states[] = {1, 1, 0, 0, 1, 2, 3, 3};
            gPilotResult[8] = VarGet(VAR_0x402D);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_NUGGET);
            if (gPilotResult[8] != states[gPilotCase-1] || gPilotResult[9] != (gPilotCase >= 7))
                gPilotResult[7] = 15;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--before', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build / ('relay-before' if args.before else 'relay-pt' if args.ptbr else 'relay')
    out.mkdir(exist_ok=True)
    if args.before:
        run_paths(build, out, [[PANEL], [TECH], [HOST]])
        return
    hook = '#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, CHECK + SAVE + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, INTERACT + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', """
    WarpIntoMap();
    GameSettings_SetLanguage(TEST_LANGUAGE);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    if (gPilotCase == 5) VarSet(VAR_0x402D, 1);
    if (gPilotCase == 7) VarSet(VAR_0x402D, 2);
""".replace('TEST_LANGUAGE', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN'))
    # The generic walking fixture defeats every regional trainer. Keep the
    # east studio occupied so the DJ actually gives the invasion clue.
    setup = driver.replace_once(setup, '        EXTRA_FLAGS', """
        EXTRA_FLAGS
        FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
""")
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[PANEL], [PANEL], [TECH], [TECH], [TECH], [TECH], [HOST], [HOST]])


if __name__ == '__main__':
    main()
