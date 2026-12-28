"""Exercise the red Gyarados encounter in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_LAKE_OF_RAGE', 32, 36)
BATTLE = """
    if (gMain.inBattle)
    {
        gPilotResult[8] = 1;
        gPilotResult[9] = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES);
        gPilotResult[10] = IsMonShiny(&gEnemyParty[0]);
        gPilotResult[11] = GetMonData(&gEnemyParty[0], MON_DATA_LEVEL);
        if (++sCoastFrames % 100 == 0 && sCoastFrames < 1900)
            gPilotShot = 30 + sCoastFrames / 100;
        if (gBattlescriptCurrInstr && *gBattlescriptCurrInstr == 0xF3)
            gPilotKeys = sCoastFrames % 8 < 3 ? B_BUTTON : 0;
        else
            gPilotKeys = sCoastFrames % 8 < 3 ? A_BUTTON : 0;
        return;
    }
    if (gPilotResult[8] == 1)
    {
        gPilotResult[8] = 2;
        gPilotResult[12] = gBattleOutcome;
        sCoastFrames = 0;
    }
"""
TALK = """
    if (gPilotCase == 6 && gPilotResult[8] == 2 && !gPilotResult[19]
        && sCoastFrames > 400 && field)
    {
        gPilotResult[19] = gPilotResult[12];
        gPilotResult[8] = 0;
        sCoastFrames = 0;
    }
    if (sCoastIndex == 1 && sCoastFrames < 500)
    {
        if (!gPilotResult[8])
        {
            if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
            if (sCoastFrames == 25 || sCoastFrames == 220) gPilotKeys = A_BUTTON;
        }
        if (sCoastFrames == 165)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = gPilotResult[8] ? 22 : 21;
        }
        if (sCoastFrames > 310 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
BOOT = """
    if (gPilotCase == 3)
    {
        if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK)
        {
            gPilotResult[7] = 8;
            gPilotStage = 3;
            return;
        }
        SetMainCallback2(CB2_ContinueSavedGame);
    }
    else
        SetMainCallback2(CB2_NewGame);
"""
CHECK = """
            gPilotResult[13] = VarGet(VAR_0x402E);
            gPilotResult[14] = gPlayerPartyCount;
            gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
            gPilotResult[16] = IsMonShiny(&gPlayerParty[1]);
            if (gPilotCase == 4)
            {
                struct BoxPokemon *box = GetBoxedMonPtr(0, 0);
                u32 ot = GetBoxMonData(box, MON_DATA_OT_ID);
                u32 pid = GetBoxMonData(box, MON_DATA_PERSONALITY);
                gPilotResult[17] = GetBoxMonData(box, MON_DATA_SPECIES);
                gPilotResult[18] = GET_SHINY_VALUE(ot, pid) < 8;
            }
            if (gPilotCase == 2)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK) gPilotResult[7] = 9;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('lake-pre' if args.baseline else 'lake-pt' if args.ptbr else 'lake-post')
    out.mkdir(exist_ok=True)
    hook = '#include "pokemon_storage_system.h"\n#include "event_data.h"\n#include "save.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    setup = '#include "pokemon_storage_system.h"\nextern volatile u32 gPilotCase;\n#include "game_settings.h"\n#include "item.h"\n' + driver.SETUP
    setup = setup.replace('    CalculatePlayerPartyCount();', """
    if (gPilotCase == 4 || gPilotCase == 5)
    {
        int i, j;
        for (i = 1; i < PARTY_SIZE; i++) gPlayerParty[i] = gPlayerParty[0];
        if (gPilotCase == 5)
            for (i = 0; i < TOTAL_BOXES_COUNT; i++)
                for (j = 0; j < IN_BOX_COUNT; j++)
                    *GetBoxedMonPtr(i, j) = gPlayerParty[0].box;
    }
    CalculatePlayerPartyCount();""", 1)
    config = """
    if (gPilotCase == 6) move = MOVE_THUNDERBOLT;
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();' + config)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [('UP','POS',*START,0)], START)
    # Select RUN, Thunderbolt or a Master Ball via the player controller. Wild stats,
    # escape, throw, capture and script outcomes use the game code.
    player = (driver.GAME/'src/battle_controller_player.c').read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\nextern unsigned char gPilotResult[128];\n' + player
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase == 1 ? B_ACTION_RUN : (gPilotCase == 6 && !gPilotResult[19] ? B_ACTION_USE_MOVE : B_ACTION_USE_ITEM),0);'),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller = build/'src/battle_controller_player.c'
    controller.write_text(player)
    try:
        run_cases(build, out, 1 if args.baseline else 6)
    finally:
        controller.write_bytes((driver.GAME/'src/battle_controller_player.c').read_bytes())
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[:20]) for _, raw in records]
    print(rows)
    assert all(r[0] == 2 and r[7] == 0 for r in rows)
    if args.baseline:
        assert len(rows) == 1 and not rows[0][8]
    else:
        assert len(rows) == 6
        assert rows[0][8:15] == [2,130,1,65,4,0,1]
        assert rows[1][8:13] == [2,130,1,65,7]
        assert not rows[2][8]
        assert rows[3][12:15] == [7,1,6] and rows[3][17:19] == [130,1]
        assert rows[4][8] == 0 and rows[4][13:15] == [0,6]
        assert rows[5][19] == 1 and rows[5][12] == 7
        for row in (rows[1], rows[2], rows[5]):
            assert row[13:17] == [1,2,130,1]


if __name__ == '__main__':
    main()
