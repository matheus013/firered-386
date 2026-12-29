"""mGBA horde bag, failed capture, wipe and next normal encounter probes.

Each case begins on Route 121 in a disposable new game. Inject species and
encounter roll only. Ball checks, capture RNG, battle outcomes, contract state,
whiteout and return to field all run through game code.
"""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_route121_contracts import DESK
from test_sea_routes import run_cases

INC = '''
#include "item.h"
#include "item_menu.h"
#include "game_settings.h"
#include "constants/item_menu.h"
#include "constants/items.h"
#include "constants/moves.h"
#include "event_data.h"
#include "alpha.h"
#include "battle_setup.h"
'''
TICK = '''
    if (gPilotStage != 1) return;
    gPilotKeys = 0;
    if (++sCoastFrames > 7200)
    {
        gPilotResult[7] = 99;
        gPilotShot = 100;
        gPilotStage = 3;
        return;
    }
    if (gMain.inBattle)
    {
        if (!gPilotResult[10])
        {
            gPilotResult[10] = 1;
            gPilotResult[12 + gPilotResult[8]] = gAlphaEncounter;
            gPilotResult[14 + gPilotResult[8]] = gAlphaStars;
        }
        if (gPilotResult[22])
        {
            if (gPilotResult[22]++ == 90)
                gPilotShot = 31 + gBattlerPartyIndexes[1];
            if (gPilotResult[22] > 100 && sCoastFrames % 12 < 3) gPilotKeys = B_BUTTON;
        }
        else if (sCoastFrames % 12 < 3)
            gPilotKeys = A_BUTTON;
        return;
    }
    if (gPilotResult[10])
    {
        gPilotResult[16 + gPilotResult[8]] = gBattleOutcome;
        gPilotResult[8]++;
        gPilotResult[10] = 0;
        sCoastIdle = 0;
    }
    if (gMain.callback1 != CB1_Overworld || ArePlayerFieldControlsLocked() || gPaletteFade.active)
    {
        if (sCoastFrames % 12 < 3) gPilotKeys = A_BUTTON;
        return;
    }
    if (gPilotResult[8] == 1 && gPilotResult[16] == B_OUTCOME_LOST
        && (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HOENN_ROUTE121)
            && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HOENN_ROUTE121))) return;
    if (++sCoastIdle != 150) return;
    if (gPilotResult[8] != 0)
    {
        gPilotShot = 41 + gPilotResult[8];
        if (gAlphaEncounter != ALPHA_NONE || gAlphaStars)
            gPilotResult[7] = 1;
        if (gPilotResult[8] == 2)
        {
            gPilotResult[27] = VarGet(VAR_ROUTE121_CONTRACT);
            gPilotStage = 3;
            return;
        }
        gPilotResult[18] = VarGet(VAR_ROUTE121_CONTRACT);
        gPilotResult[19] = BagGetQuantityByItemId(ITEM_POKE_BALL);
        gPilotResult[28] = gPlayerPartyCount;
    }
    else
    {
        gBagMenuState.pocket = OPEN_BAG_POKEBALLS;
        gPilotResult[11] = BagGetQuantityByItemId(ITEM_POKE_BALL);
        if (gPilotCase > 1)
            VarSet(VAR_ROUTE121_CONTRACT, gPilotCase == 2 || gPilotCase == 5 ? CONTRACT_RAID : CONTRACT_ALPHA);
    }
    ZeroEnemyPartyMons();
    if (gPilotResult[8])
        CreateMon(&gEnemyParty[0], SPECIES_MAGIKARP, 3, 12, FALSE, 0, OT_ID_PLAYER_ID, 0);
    else if (gPilotCase >= 3 && gPilotCase != 4)
    {
        u16 hp = 1;
        u16 move = MOVE_SPLASH;
        u8 i;
        SetMonData(&gPlayerParty[0], MON_DATA_HP, &hp);
        SetMonData(&gPlayerParty[0], MON_DATA_MOVE1, &move);
        CreateMon(&gEnemyParty[0], SPECIES_TAUROS, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        move = MOVE_AERIAL_ACE;
        for (i=0;i<4;i++) SetMonData(&gEnemyParty[0], MON_DATA_MOVE1 + i, &move);
    }
    else if (gPilotCase == 1)
        CreateMon(&gEnemyParty[0], SPECIES_POOCHYENA, 15, 12, FALSE, 0, OT_ID_PLAYER_ID, 0);
    else
        CreateMon(&gEnemyParty[0], SPECIES_BELDUM, 20, 12, FALSE, 0, OT_ID_PLAYER_ID, 0);
    StartLandWildBattle();
}
'''
ACTION = '''
    u8 slot = gBattlerPartyIndexes[1];
    u8 choice = B_ACTION_RUN;
    gPilotResult[22] = 0;
    if (!gPilotResult[8])
    {
        if (IsHordeGuardActive())
            choice = gPilotResult[20] & (1 << slot) ? B_ACTION_USE_MOVE : B_ACTION_USE_ITEM;
        else if (gPilotCase == 2 || gPilotCase == 4)
            choice = gPilotResult[21] ? B_ACTION_RUN : B_ACTION_USE_ITEM;
        else if (gPilotCase != 1)
            choice = B_ACTION_USE_MOVE;
    }
    BtlController_EmitTwoReturnValues(1, choice, 0);
    PlayerBufferExecCompleted();
'''
EXTERN = '''
extern volatile unsigned int gPilotCase;
extern unsigned char gPilotResult[128];
'''


def instrument(build, ptbr):
    hook = INC + driver.HOOK.split("void CoastTick(void)")[0] + "void CoastTick(void)\n{\n" + TICK
    setup = INC + driver.SETUP.replace('    WarpIntoMap();', """
    WarpIntoMap();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    AddBagItem(ITEM_POKE_BALL, 5);
    gSaveBlock2Ptr->optionsBattleSceneOff = TRUE;
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    """ + ('GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);' if ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [], DESK)
    # Pin rolls to the ordinary bucket on the second encounter even when still
    # on the contract route. The first encounter uses real contracts or horde.
    p = build / 'src/battle_setup.c'
    marker = '    u16 contract = Route121Contract();'
    a = p.read_text()
    i = a.index(marker)
    p.write_text(EXTERN + a[:i] + a[i:].replace(marker, marker + '''
    if (gPilotResult[8] || gPilotCase == 1)
    {
        AlphaPrepareEncounter(gPilotResult[8] ? 511 : 7);
        return;
    }
''', 1))
    # Instrument only the action and move selection. The bag remains interactive.
    p = build / 'src/battle_controller_player.c'
    a = '#include "global.h"\n#include "alpha_battle.h"\n' + EXTERN + p.read_text()
    for name, body in [('Action', ACTION), ('Move', '    BtlController_EmitTwoReturnValues(1,10,1<<8);\n    PlayerBufferExecCompleted();')]:
        anchor = 'static void PlayerHandleChoose' + name + '(void)\n{'
        i = a.index(anchor) + len(anchor)
        a = a[:i] + '\n' + body + a[a.index('\n}', i):]
    p.write_text(a)
    p = build / 'src/item_use.c'
    marker = '    if (IsHordeGuardActive())\n'
    wait = 'static void Task_WaitForGuardMessage(u8 taskId)\n{'
    code = driver.replace_once(p.read_text(), wait, wait + """
    if (gPilotResult[22] == 90)
        gPilotResult[29] |= 1 << gBattlerPartyIndexes[1];
""")
    p.write_text(EXTERN + driver.replace_once(code, marker, '''
    if (IsHordeGuardActive())
    {
        gPilotResult[20] |= 1 << gBattlerPartyIndexes[1];
        gPilotResult[22] = 1;
        gPilotResult[24 + gBattlerPartyIndexes[1]] = BagGetQuantityByItemId(ITEM_POKE_BALL);
    }
''' + marker))
    p = build / 'src/battle_script_commands.c'
    marker = 'gBattlescriptCurrInstr = BattleScript_ShakeBallThrow;'
    p.write_text(EXTERN + driver.replace_once(p.read_text(), marker, 'gPilotResult[21]++;\n                ' + marker))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build/'alpha-recovery'
    out.mkdir(exist_ok=True)
    instrument(build, args.ptbr)
    run_cases(build, out, 5)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert len(records) == 5
    for number, raw in records:
        n = int(number)
        row = bytes.fromhex(raw)
        print(n, list(row[:30]))
        assert row[7] == 0 and row[8] == 2 and row[11] == 5
        assert row[12:16] == bytes([[2,3,1,1,3][n-1], 0, 3 if n in (2,5) else 0, 0])
        assert row[16:18] == bytes([2 if n in (3,5) else 4, 4])
        assert row[18] == row[27] == [0,2,1,1,2][n-1]
        assert row[19] == (4 if n in (2,4) else 5) and row[28] == 1
        assert row[21] == int(n in (2,4))
        if n == 1:
            assert row[20] == row[29] == 3 and row[24:26] == bytes([5,5])
    print("PASS bag guard blocks, missed throws and losses, each followed by ordinary encounter")


if __name__ == '__main__':
    main()
