"""Isolated real regional contract battles, after injecting the eligible land species."""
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
    if (gPilotResult[8] == 2 && !field)
    {
        if (sCoastFrames == 90)
            gPilotShot = 85;
        if (sCoastFrames > 90 && sCoastFrames % 12 < 3)
            gPilotKeys = A_BUTTON;
        return;
    }
    if (!gPilotResult[8])
    {
        if (sCoastFrames == 60 && field)
        {
            u8 area = GetCurrentRegionMapSectionId();
            if (gPilotCase > 4) FlagSet(FLAG_CONTRACT_KANTO);
            else if (gPilotCase > 2) FlagSet(FLAG_CONTRACT_JOHTO);
            Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
            Nuzlocke_Start();
            gSaveBlock2Ptr->challenge.encounters[area / 8] |= 1 << (area % 8);
            VarSet(VAR_ROUTE121_CONTRACT, gPilotCase % 2 ? CONTRACT_ALPHA : CONTRACT_RAID);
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
                || gPilotResult[16] != (gPilotCase % 2 ? CONTRACT_ALPHA_DONE : CONTRACT_RAID_DONE))
                gPilotResult[7] = 17;
"""
INCLUDES = """
#include "nuzlocke.h"
#include "alpha.h"
#include "item.h"
#include "constants/items.h"
#include "event_data.h"
#include "region_map.h"
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    outcome = parser.add_mutually_exclusive_group()
    outcome.add_argument('--capture', action='store_true')
    outcome.add_argument('--flee', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / 'contracts82battle'
    out.mkdir(exist_ok=True)
    start, check = START, CHECK
    hook = INCLUDES + driver.HOOK
    if args.flee:
        # Run in Hardcore with the encounter spent. Neither contract may pay out.
        check = check.replace("B_OUTCOME_WON", "B_OUTCOME_RAN")
        check = check.replace("CONTRACT_ALPHA_DONE", "CONTRACT_ALPHA").replace("CONTRACT_RAID_DONE", "CONTRACT_RAID")
        check += """
            if (gAlphaEncounter != ALPHA_NONE || gAlphaStars != 0)
                gPilotResult[7] = 18;
"""
        actions = [('Action', 'BtlController_EmitTwoReturnValues(1,B_ACTION_RUN,0);')]
    elif args.capture:
        hook = '#include "item.h"\n#include "constants/items.h"\n' + hook
        start = start[:start.index("            u8 area")] + start[start.index("            if (gPilotCase >"):]
        start = start[:start.index("            Nuzlocke_")] + "            AddBagItem(ITEM_MASTER_BALL, 1);\n" + start[start.index("            VarSet"):]
        check = check.replace("B_OUTCOME_WON", "B_OUTCOME_CAUGHT")
        actions = [('Action', 'BtlController_EmitTwoReturnValues(1,B_ACTION_USE_ITEM,0);'),
                   ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]
    check += """
            gPilotResult[32] = BagGetQuantityByItemId(ITEM_EV_KIT)
                + BagGetQuantityByItemId(ITEM_IV_CAP) + BagGetQuantityByItemId(ITEM_GOLD_CAP)
                + BagGetQuantityByItemId(ITEM_RAID_MINT) + BagGetQuantityByItemId(ITEM_ABILITY_CAP);
            if (gPilotResult[32] != EXPECTED_LOOT)
                gPilotResult[7] = 19;
""".replace("EXPECTED_LOOT", "0" if args.flee else "(gPilotCase % 2 ? 0 : 1)")
    if args.flee or args.capture:
        controller = build / 'src/battle_controller_player.c'
        player = '#include "constants/items.h"\n' + controller.read_text()
        for name, body in actions:
            anchor = 'static void PlayerHandleChoose' + name + '(void)\n{'
            pos = player.index(anchor) + len(anchor)
            player = player[:pos] + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[player.index('\n}', pos):]
        controller.write_text(player)
    action = BATTLE.replace('gPilotResult[8] = 1;', """
        gPilotResult[8] = 1;
        if (!Nuzlocke_CanCatch() && Nuzlocke_IsActive() &&
            gAlphaEncounter == (gPilotCase % 2 ? ALPHA_SOLO : ALPHA_RAID))
            gPilotResult[15] = 1;
    """)
    if args.capture:
        action = action.replace("!Nuzlocke_CanCatch() && Nuzlocke_IsActive() &&", "")
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', action),
        ('    if (arrived && field && surf == step->surfing)', start),
        ('            gPilotResult[0] = sCoastIndex;', check),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = driver.replace_once(driver.SETUP, '    WarpIntoMap();', """
    WarpIntoMap();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    gSaveBlock2Ptr->optionsBattleSceneOff = TRUE;
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""")
    if args.ptbr:
        hook = '#include "game_settings.h"\n' + hook
        setup = '#include "game_settings.h"\n' + setup.replace("    WarpIntoMap();", "    WarpIntoMap();\n    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);")
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[location] for location in
                  (DESK, ('MAP_JOHTO_ROUTE29', 10, 9), ('MAP_ROUTE1', 9, 10)) for _ in range(2)])


if __name__ == '__main__':
    main()
