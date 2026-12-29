"""Isolated real Route 121 wild battles, after injecting the eligible land species."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_red_gyarados import BATTLE
from test_victory_road import run_paths
from test_route121_contracts import DESK

# Inject a common eligible target instead of waiting for a random grass step.
# The production battle setup selects the Alpha or raid, including offer and traits.
START = """
    if (!gPilotResult[8])
    {
        if (sCoastFrames == 60 && field)
        {
            u8 area = GetCurrentRegionMapSectionId();
            Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
            Nuzlocke_Start();
            gSaveBlock2Ptr->challenge.encounters[area / 8] |= 1 << (area % 8);
            VarSet(VAR_ROUTE121_CONTRACT, gPilotCase == 1 ? CONTRACT_ALPHA : CONTRACT_RAID);
            ZeroEnemyPartyMons();
            CreateMon(&gEnemyParty[0], SPECIES_POOCHYENA, 26, 12, FALSE, 0, OT_ID_PLAYER_ID, 0);
            StartLandWildBattle();
        }
        if (sCoastFrames > 70)
            gPilotKeys = (sCoastFrames % 12 < 3) ? A_BUTTON : 0;
        return;
    }
"""
CHECK = """
            gPilotResult[16] = VarGet(VAR_ROUTE121_CONTRACT);
            if (gPilotResult[12] != B_OUTCOME_WON || !gPilotResult[15]
                || gPilotResult[16] != (gPilotCase == 1 ? CONTRACT_ALPHA_DONE : CONTRACT_RAID_DONE))
                gPilotResult[7] = 17;
"""
INCLUDES = """
#include "nuzlocke.h"
#include "alpha.h"
#include "event_data.h"
#include "region_map.h"
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / 'contracts82battle'
    out.mkdir(exist_ok=True)
    hook = INCLUDES + driver.HOOK
    action = BATTLE.replace('gPilotResult[8] = 1;', """
        gPilotResult[8] = 1;
        if (!Nuzlocke_CanCatch() && Nuzlocke_IsActive() &&
            gAlphaEncounter == (gPilotCase == 1 ? ALPHA_SOLO : ALPHA_RAID))
            gPilotResult[15] = 1;
    """)
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', action),
        ('    if (arrived && field && surf == step->surfing)', START),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = driver.replace_once(driver.SETUP, '    WarpIntoMap();', """
    WarpIntoMap();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    gSaveBlock2Ptr->optionsBattleSceneOff = TRUE;
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""")
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[DESK], [DESK]])


if __name__ == '__main__':
    main()
