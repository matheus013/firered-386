"""Run isolated Hoenn legend encounters in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_red_gyarados import BATTLE
from test_sea_routes import run_cases
from test_johto_legends import TALK

ORIGIN = ('MAP_HOENN_CAVE_OF_ORIGIN_B1F', 9, 14)
SEAFLOOR = ('MAP_HOENN_SEAFLOOR_CAVERN_ROOM9', 16, 43)
# Map, position, story stage, active flags on arrival, species, expected flags.
CASES = [
    (*ORIGIN, 15, 0, 405, 1),
    (*SEAFLOOR, 15, 1, 404, 3),
    (*ORIGIN, 14, 0, 0, 0),
    (*SEAFLOOR, 14, 0, 0, 0),
    (*ORIGIN, 15, 1, 0, 1),
    (*SEAFLOOR, 15, 2, 0, 2),
    (*ORIGIN, 15, 0, 405, 0),  # flee
    (*SEAFLOOR, 15, 0, 404, 0),  # flee
    (*ORIGIN, 15, 0, 405, 0),  # normal KO
    (*SEAFLOOR, 15, 0, 404, 0),
    (*ORIGIN, 15, 0, 405, 1),  # hardcore KO
    (*SEAFLOOR, 15, 0, 404, 2),
]

CHECK = """
            int i;
            gPilotResult[17] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES) >> 8;
            for (i = 0; i < 2; i++)
                if (FlagGet(FLAG_0x8F5 + i)) gPilotResult[13] |= 1 << i;
            gPilotResult[14] = gPlayerPartyCount;
            gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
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
    out = build / ('weather-pre' if args.baseline else 'weather-pt' if args.ptbr else 'weather-post')
    out.mkdir(exist_ok=True)
    talk = TALK.replace('gPilotKeys = DPAD_UP;', 'gPilotKeys = 0;') if args.baseline else TALK
    battle = BATTLE.replace('gPilotResult[8] = 1;', 'gPilotResult[8] = 1; gPilotResult[16] = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES) >> 8;')
    hook = '#include "event_data.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', battle),
        ('    if (arrived && field && surf == step->surfing)', talk),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    starts, rows = [], []
    for i, (name, x, y, state, flags, *_) in enumerate(CASES, 1):
        starts.append(f'case {i}: SetWarpDestination(MAP_GROUP({name}), MAP_NUM({name}), -1, {x}, {y}); VarSet(VAR_HOENN_STORY, {state}); mask = {flags}; break;')
        rows.append(f'{{0, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, 0, 1}}')
    hook = hook.replace('COAST_STEPS', ',\n'.join(rows))
    hook = hook.replace('step = &sCoastSteps[sCoastIndex]', 'step = &sCoastSteps[gPilotCase - 1]')
    hook = hook.replace('++sCoastIndex == ARRAY_COUNT(sCoastSteps)', '++sCoastIndex == 1')
    setup = '#include "nuzlocke.h"\n#include "game_settings.h"\n#include "item.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = setup.replace('SPECIES_BLASTOISE', '(gPilotCase >= 9 ? SPECIES_MEWTWO : SPECIES_BLASTOISE)')
    setup = setup.replace('MOVE_SURF', '(gPilotCase >= 9 ? (gPilotCase % 2 ? MOVE_ICE_BEAM : MOVE_THUNDERBOLT) : MOVE_SURF)')
    anchor = next(line for line in setup.splitlines() if 'SetWarpDestination(' in line)
    setup = driver.replace_once(setup, anchor, """
    int mask = 0, i;
    switch (gPilotCase) {
    """ + '\n'.join(starts) + """
    }
    for (i = 0; i < 2; i++)
        if (mask & (1 << i)) FlagSet(FLAG_0x8F5 + i);
    Nuzlocke_ChooseMode(gPilotCase >= 11 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    Nuzlocke_Start();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""" + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [])
    # Instrument action selection only. Battle outcome, party and event flags are live.
    controller = build/'src/battle_controller_player.c'
    original = controller.read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\n' + original
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase >= 9 ? B_ACTION_USE_MOVE : (gPilotCase >= 7 ? B_ACTION_RUN : B_ACTION_USE_ITEM),0);'),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller.write_text(player)
    try:
        run_cases(build, out, 2 if args.baseline else len(CASES))
    finally:
        controller.write_text(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[:18]) for _, raw in records]
    print(rows)
    assert len(rows) == (2 if args.baseline else len(CASES))
    for i, (row, (_, x, y, _, before, species, after)) in enumerate(zip(rows, CASES), 1):
        assert row[0] == 1 and row[4:8] == [x, y, 0, 0], i
        if args.baseline or not species:
            assert row[8] == 0 and row[13:16] == [before, 1, 0], i
        else:
            assert row[16] == 1 and row[17] == int(i < 7), i
            assert row[8:10] == [2, species & 255] and row[11] == 70, i
            if i >= 9:
                assert row[12:16] == [1, after, 1, 0], i
            elif i >= 7:
                assert row[12:16] == [4, before, 1, 0], i
            else:
                assert row[12:16] == [7, after, 2, species & 255], i


if __name__ == '__main__':
    main()
