"""Deposit a party member and buy it back at both regional day cares in mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_regional_daycare import DOORS, visit
from test_victory_road import run_paths

# Keep pressing A through the normal yes/no menu and party selector, stopping
# as soon as field control returns. The second conversation withdraws the mon.
TALK = """
    if (sCoastIndex == sStops[gPilotCase-1] + 4 && gPilotResult[8] < 2)
    {
        u16 stored = GetBoxMonData(&gSaveBlock1Ptr->route5DayCareMon.mon, MON_DATA_SPECIES);
        u8 phase = gPilotResult[8];
        bool8 done = phase == 0 ? stored != SPECIES_NONE : stored == SPECIES_NONE;
        if (done && field && sCoastFrames > 40)
        {
            u8 slot = 9 + phase * 3;
            gPilotResult[slot] = stored;
            gPilotResult[slot+1] = CalculatePlayerPartyCount();
            gPilotResult[slot+2] = GetMoney(&gSaveBlock1Ptr->money) / 100;
            if (!phase && (stored != SPECIES_EEVEE || gPlayerPartyCount != 1))
                gPilotResult[7] = 3;
            if (phase && (gPlayerPartyCount != 2 || GetMoney(&gSaveBlock1Ptr->money) != 900
                || GetMonData(&gPlayerParty[1], MON_DATA_SPECIES) != SPECIES_EEVEE))
                gPilotResult[7] = 4;
            gPilotResult[8]++;
            sCoastFrames = 0;
            return;
        }
        if (sCoastFrames > 24 && sCoastFrames % 16 < 3) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 160 || sCoastFrames == 290)
            gPilotShot = 21 + phase * 2 + (sCoastFrames == 290);
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('transaction-pt' if args.ptbr else 'transaction')
    out.mkdir(exist_ok=True)
    hook = '#include "money.h"\n' + driver.HOOK
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = driver.replace_once(hook, anchor, """
    if (gMain.callback1 != CB1_Overworld && sCoastIndex == sStops[gPilotCase-1] + 4)
    {
        gPilotKeys = (++sCoastFrames % 16 < 3) ? A_BUTTON : 0;
        if (sCoastFrames > 1800) { gPilotResult[7] = 5; gPilotStage = 3; }
        return;
    }
""" + anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, TALK + anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n' + driver.SETUP
    setup = setup.replace('    CalculatePlayerPartyCount();', """
    gPlayerParty[1] = gPlayerParty[0];
    CreateMon(&gPlayerParty[0], SPECIES_EEVEE, 25, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();
    SetMoney(&gSaveBlock1Ptr->money, 1000);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(LANGUAGE_TEST);
""", 1).replace('LANGUAGE_TEST', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    setup = setup.replace('SetMonData(&gPlayerParty[0], MON_DATA_MOVE1', 'SetMonData(&gPlayerParty[1], MON_DATA_MOVE1')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [visit(d, 4) for d in DOORS])


if __name__ == '__main__':
    main()
