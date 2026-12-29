"""Exercise horde succession and temporary raid HP in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases

from test_red_gyarados import START, BATTLE, TALK

# Use the existing Lake of Rage trigger as the local battle entry. This deliberately
# bypasses terrain rolls, but uses the real battle and capture state machines.
INTRO = """
    {
        extern volatile u32 gPilotCase;
        extern u8 gPilotResult[128];
        gAlphaEncounter = gPilotCase == 1 ? ALPHA_HORDE :
                          gPilotCase == 5 ? ALPHA_SOLO :
                          gPilotCase == 6 ? ALPHA_NONE :
                          gPilotCase == 4 ? ALPHA_LEGENDARY_RAID : ALPHA_RAID;
        gAlphaStars = gPilotCase >= 2 && gPilotCase <= 4 ? gPilotCase - 1 : 0;
        gPilotResult[20] = gEnemyParty[0].maxHP;
        gPilotResult[21] = gEnemyParty[0].maxHP >> 8;
        if (gPilotCase == 1)
        {
            gEnemyParty[2] = gEnemyParty[0];
            CreateMon(&gEnemyParty[0], SPECIES_MAGIKARP, 3, 12, FALSE, 0, OT_ID_PLAYER_ID, 0);
            CreateMon(&gEnemyParty[1], SPECIES_GOLDEEN, 4, 12, FALSE, 0, OT_ID_PLAYER_ID, 0);
            CalculateEnemyPartyCount();
        }
    }
"""
ACTION = """
    u8 slot = gBattlerPartyIndexes[1];
    gPilotResult[22] |= 1 << slot;
    if (IsHordeGuardActive())
    {
        gPilotResult[23] |= 1 << slot;
        // Force one Master Ball past the bag UI per guard, then defeat it.
        if (!(gPilotResult[26] & (1 << slot)))
        {
            gPilotResult[26] |= 1 << slot;
            BtlController_EmitTwoReturnValues(1, B_ACTION_USE_ITEM, 0);
        }
        else
            BtlController_EmitTwoReturnValues(1, B_ACTION_USE_MOVE, 0);
    }
    else
    {
        gPilotResult[24] = gBattleMons[1].maxHP;
        gPilotResult[25] = gBattleMons[1].maxHP >> 8;
        BtlController_EmitTwoReturnValues(1, B_ACTION_USE_ITEM, 0);
    }
"""
CHECK = """
            gPilotResult[14] = gPlayerPartyCount;
            gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
            gPilotResult[16] = gPlayerParty[1].maxHP;
            gPilotResult[17] = gPlayerParty[1].maxHP >> 8;
            gPilotResult[18] = gPlayerParty[1].hp;
            gPilotResult[19] = gPlayerParty[1].hp >> 8;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('horde-pt' if args.ptbr else 'horde-en')
    out.mkdir(exist_ok=True)
    hook = '#include "pokemon_storage_system.h"\n#include "event_data.h"\n#include "save.h"\n' + driver.HOOK
    battle_hook = BATTLE.replace('sCoastFrames < 1900', 'sCoastFrames < 3400')
    battle_hook = driver.replace_once(battle_hook, '        if (gBattlescriptCurrInstr', """
        if (sCoastFrames > 500 && sCoastFrames < 700 && sCoastFrames % 10 == 0)
            gPilotShot = 70 + (sCoastFrames - 500) / 10;
        if (gBattlescriptCurrInstr""")
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', battle_hook),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = '#include "pokemon_storage_system.h"\nextern volatile u32 gPilotCase;\n#include "game_settings.h"\n#include "item.h"\n' + driver.SETUP
    config = """
    move = MOVE_THUNDERBOLT;
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();' + config)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [('UP','POS',*START,0)], START)
    # Select Thunderbolt or a Master Ball via the player controller. Wild stats,
    # throws, captures and script outcomes use the game code.
    player = (driver.GAME/'src/battle_controller_player.c').read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\nextern unsigned char gPilotResult[128];\n' + player
    player = '#include "global.h"\n#include "alpha_battle.h"\n' + player
    for name, body in [('Action', ACTION),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller = build/'src/battle_controller_player.c'
    commands = build/'src/battle_script_commands.c'
    original_commands = commands.read_text()
    blocked = 'gBattlescriptCurrInstr = BattleScript_NuzlockeCaptureBlocked;'
    # Record the real throw handler reaching the rejection branch for each slot.
    commands.write_text('extern unsigned char gPilotResult[128];\n' +
                        driver.replace_once(original_commands, blocked,
                                            'gPilotResult[27] |= 1 << gBattlerPartyIndexes[1];\n        ' + blocked))
    battle = build/'src/battle_main.c'
    original = battle.read_text()
    battle.write_text(driver.replace_once(original, 'void CB2_InitBattle(void)\n{', 'void CB2_InitBattle(void)\n{' + INTRO))
    controller.write_text(player)
    try:
        run_cases(build, out, 6)
    finally:
        commands.write_text(original_commands)
        controller.write_bytes((driver.GAME/'src/battle_controller_player.c').read_bytes())
        battle.write_text(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [bytes.fromhex(raw) for _, raw in records]
    assert len(rows) == 6
    for i, row in enumerate(rows):
        print(i+1, list(row[:28]))
        assert row[26:28] == (bytes([3, 3]) if i == 0 else bytes(2))
        assert row[0] == 2 and row[7] == 0 and row[12] == 7
        assert row[14:16] == bytes([2, 130])
        assert row[22:24] == (bytes([7,3]) if i == 0 else bytes([1,0]))
        assert row[16:18] == row[18:20] == row[20:22]
        base = int.from_bytes(row[20:22], 'little')
        assert int.from_bytes(row[24:26], 'little') == base * [5,8,10,12,5,4][i] // 4


if __name__ == '__main__':
    main()
