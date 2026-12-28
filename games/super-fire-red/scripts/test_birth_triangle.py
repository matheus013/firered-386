"""Solve the Birth Island triangle by controller input in a disposable build."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_red_gyarados import BATTLE
from test_victory_road import run_paths

# The last direction of each leg faces the stone without walking onto it.
LEGS = ['U', 'DLLLL', 'UUUUURRRU', 'DDDDDRRRR', 'UUULLLLLL',
        'RRRRR', 'DDDLL', 'LLLLL', 'RRRRRRR', 'LLLD', 'UUUU']
DIRECTIONS = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
              'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}
ISLAND = 'MAP_BIRTH_ISLAND_EXTERIOR'


def route():
    x, y = 15, 13
    path = [(ISLAND, x, y)]
    interactions = [0]
    for number, leg in enumerate(LEGS, 1):
        for i, key in enumerate(leg):
            direction, dx, dy = DIRECTIONS[key]
            touch = i == len(leg)-1
            if not touch:
                x += dx
                y += dy
            path.append((direction, ISLAND, x, y))
            interactions.append(number if touch else 0)
    return path, interactions


TOUCH = """
    if (arrived)
    {
        static const u8 actions[] = {ACTIONS};
        u8 stage = actions[sCoastIndex % ARRAY_COUNT(actions)];
        if (stage && !gPilotResult[8])
        {
            if (sCoastFrames == 2) gPilotKeys = step->keys;
            if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 50) gPilotShot = 71 + stage;
            if (sCoastFrames < 90 || stage == 11) return;
            if (VarGet(VAR_DEOXYS_INTERACTION_NUM) != stage)
                gPilotResult[7] = 5;
        }
        if (gPilotResult[8] == 2 && sCoastFrames % 12 == 0)
            gPilotKeys = B_BUTTON;
    }
"""
CHECK = """
            if (gPilotResult[8] != 2 || gPilotResult[11] != 30)
                gPilotResult[7] = 6;
            if (gPilotCase == 1 && (!FlagGet(FLAG_FOUGHT_DEOXYS) ||
                GetMonData(&gPlayerParty[1], MON_DATA_SPECIES) != SPECIES_DEOXYS ||
                !GetMonData(&gPlayerParty[1], MON_DATA_MODERN_FATEFUL_ENCOUNTER)))
                gPilotResult[7] = 7;
            if (gPilotCase == 2 && (gPilotResult[12] != B_OUTCOME_WON ||
                FlagGet(FLAG_FOUGHT_DEOXYS) || !FlagGet(FLAG_DEOXYS_FLEW_AWAY)))
                gPilotResult[7] = 8;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build/'triangle'
    out.mkdir(exist_ok=True)
    path, actions = route()
    hook = '#include "event_data.h"\n' + driver.HOOK
    for anchor, addition in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE.replace('30 + sCoastFrames', '100 + sCoastFrames')),
        ('    if (arrived && field && surf == step->surfing)', TOUCH.replace('ACTIONS', ','.join(map(str, actions)))),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, addition+anchor)
    setup = '#include "item.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = setup.replace('SPECIES_BLASTOISE', 'SPECIES_GROUDON').replace('MOVE_SURF', 'MOVE_EARTHQUAKE')
    setup = driver.replace_once(setup, '    WarpIntoMap();', """
    if (gPilotCase == 1) FlagSet(FLAG_DEOXYS_FLEW_AWAY);
    WarpIntoMap();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""")
    controller = build/'src/battle_controller_player.c'
    original = controller.read_bytes()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\n' + original.decode()
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase == 2 ? B_ACTION_USE_MOVE : B_ACTION_USE_ITEM,0);'),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    try:
        controller.write_text(player)
        with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
            run_paths(build, out, [path, path])
    finally:
        controller.write_bytes(original)


if __name__ == '__main__':
    main()
