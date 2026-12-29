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

SUMMIT = ('MAP_HOENN_SKY_PILLAR_TOP', 14, 7)
SPACE = ('MAP_HOENN_MOSSDEEP_CITY', 67, 17)
PIER = ('MAP_HOENN_PACIFIDLOG_TOWN', 10, 17)
# Bit order follows FLAGS below, independent of the gaps in flag numbers.
FLAGS = ['FLAG_0x8F5', 'FLAG_0x8F6', 'FLAG_0x8F9', 'FLAG_0x8FA', 'FLAG_0x8FB']
SKY_CASES = [
    (*SUMMIT, 15, 3, 406, 7),
    (*SPACE, 15, 7, 408, 15),
    (*PIER, 15, 7, 407, 23),
    (*SUMMIT, 15, 1, 0, 1),
    (*SUMMIT, 15, 2, 0, 2),
    (*SPACE, 15, 3, 0, 3),
    (*PIER, 15, 3, 0, 3),
    (*SUMMIT, 15, 7, 0, 7),
    (*SPACE, 15, 15, 0, 15),
    (*PIER, 15, 23, 0, 23),
    (*SUMMIT, 15, 3, 406, 3),  # flee
    (*SPACE, 15, 7, 408, 7),
    (*PIER, 15, 7, 407, 7),
    (*SUMMIT, 15, 3, 406, 3),  # normal KO
    (*SPACE, 15, 7, 408, 7),
    (*PIER, 15, 7, 407, 7),
    (*SUMMIT, 15, 3, 406, 7),  # hardcore KO
    (*SPACE, 15, 7, 408, 15),
    (*PIER, 15, 7, 407, 23),
]

REGI_FLAGS = ['FLAG_0x8FC', 'FLAG_0x8FD', 'FLAG_0x8FE']
REGI_SITES = [('DESERT_RUINS', 401), ('ISLAND_CAVE', 402), ('ANCIENT_TOMB', 403)]
REGI_CASES = []
for action in ('catch', 'hidden', 'flee', 'normal', 'hardcore'):
    for bit, (site, species) in enumerate(REGI_SITES):
        mask = 1 << bit if action == 'hidden' else 0
        after = 1 << bit if action in ('catch', 'hardcore') else mask
        REGI_CASES.append(('MAP_HOENN_' + site, 8, 8, 0, mask, 0 if mask else species, after))

OBSERVATORY = ('MAP_HOENN_MOSSDEEP_CITY_SPACE_CENTER_2F', 6, 3)
STAR_CASES = [
    (*OBSERVATORY, 15, 1, 409, 3),  # available immediately after Rayquaza
    (*OBSERVATORY, 15, 0, 0, 0),    # sky still covered
    (*OBSERVATORY, 17, 3, 0, 3),    # already caught
    (*OBSERVATORY, 16, 1, 409, 1),  # flee during the radio mission
    (*OBSERVATORY, 17, 1, 409, 1),  # normal KO
    (*OBSERVATORY, 17, 1, 409, 3),  # hardcore KO
]

CHECK = """
            static const u16 flags[] = {TEST_FLAGS};
            int i;
            gPilotResult[18] = VarGet(VAR_HOENN_STORY);
            gPilotResult[17] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES) >> 8;
            for (i = 0; i < ARRAY_COUNT(flags); i++)
                if (FlagGet(flags[i])) gPilotResult[13] |= 1 << i;
            gPilotResult[14] = gPlayerPartyCount;
            gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--regis', action='store_true', help='Check all three ruins')
    group.add_argument('--sky', action='store_true', help='Check Rayquaza, Latios and Latias')
    group.add_argument('--star', action='store_true', help='Check Jirachi at the Space Center')
    args = parser.parse_args()
    cases = SKY_CASES if args.sky else CASES
    prefix = 'sky' if args.sky else 'weather'
    total = (3 if args.sky else 2) if args.baseline else len(cases)
    flee, knockout, hardcore = (11, 14, 17) if args.sky else (7, 9, 11)
    flag_ids = FLAGS
    if args.star:
        flag_ids = ['FLAG_0x8F9', 'FLAG_0x8FF']
        cases, prefix = STAR_CASES, 'star'
        total = 1 if args.baseline else len(cases)
        flee, knockout, hardcore = 4, 5, 6
    if args.regis:
        if args.baseline:
            parser.error('Use test_regi_doors.py --baseline for the pre-expansion maps')
        flag_ids = REGI_FLAGS
        cases, prefix, total = REGI_CASES, 'regis', len(REGI_CASES)
        flee, knockout, hardcore = 7, 10, 13
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / (prefix + ('-pre' if args.baseline else '-pt' if args.ptbr else '-post'))
    out.mkdir(exist_ok=True)
    talk = TALK.replace('gPilotKeys = DPAD_UP;', 'gPilotKeys = 0;').replace('gPilotKeys = A_BUTTON;', 'gPilotKeys = 0;') if args.baseline else TALK
    if (args.sky or args.star) and not args.baseline:
        # Advance the extra Hardcore warning before the confirmation prompt.
        talk = talk.replace('sCoastFrames == 270', f'(gPilotCase >= {hardcore} ? sCoastFrames >= 195 && sCoastFrames % 35 == 0 : sCoastFrames == 270)')
    battle = BATTLE.replace('gPilotResult[8] = 1;', 'gPilotResult[8] = 1; gPilotResult[16] = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES) >> 8;')
    hook = '#include "event_data.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', battle),
        ('    if (arrived && field && surf == step->surfing)', talk),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    starts, rows = [], []
    for i, (name, x, y, state, flags, *_) in enumerate(cases, 1):
        starts.append(f'case {i}: SetWarpDestination(MAP_GROUP({name}), MAP_NUM({name}), -1, {x}, {y}); VarSet(VAR_HOENN_STORY, {state}); mask = {flags}; break;')
        rows.append(f'{{0, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, 0, 1}}')
    hook = hook.replace('COAST_STEPS', ',\n'.join(rows))
    hook = hook.replace('step = &sCoastSteps[sCoastIndex]', 'step = &sCoastSteps[gPilotCase - 1]')
    hook = hook.replace('++sCoastIndex == ARRAY_COUNT(sCoastSteps)', '++sCoastIndex == 1')
    setup = '#include "nuzlocke.h"\n#include "game_settings.h"\n#include "item.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = setup.replace('SPECIES_BLASTOISE', f'(gPilotCase >= {knockout} ? SPECIES_MEWTWO : SPECIES_BLASTOISE)')
    attack = 'MOVE_ICE_BEAM' if args.sky else '(gPilotCase % 2 ? MOVE_ICE_BEAM : MOVE_THUNDERBOLT)'
    if args.regis:
        attack = 'MOVE_BRICK_BREAK'
    if args.star:
        attack = 'MOVE_FLAMETHROWER'
    setup = setup.replace('MOVE_SURF', f'(gPilotCase >= {knockout} ? {attack} : MOVE_SURF)')
    anchor = next(line for line in setup.splitlines() if 'SetWarpDestination(' in line)
    setup = driver.replace_once(setup, anchor, """
    static const u16 flags[] = {TEST_FLAGS};
    int mask = 0, i;
    switch (gPilotCase) {
    """ + '\n'.join(starts) + """
    }
    for (i = 0; i < ARRAY_COUNT(flags); i++)
        if (mask & (1 << i)) FlagSet(flags[i]);
    Nuzlocke_ChooseMode(gPilotCase >= HARDCORE_CASE ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    Nuzlocke_Start();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""" + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    setup = setup.replace('TEST_FLAGS', ', '.join(flag_ids)).replace('HARDCORE_CASE', str(hardcore))
    if args.regis:
        # Puzzle progression is exercised separately through real field input.
        setup = driver.replace_once(setup, '    Nuzlocke_Start();', """
    Nuzlocke_Start();
    VarSet(VAR_0x4034, 9);
    VarSet(VAR_0x403F, 9);
    VarSet(VAR_0x4041, 9);""")
    hook = hook.replace('TEST_FLAGS', ', '.join(flag_ids))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [])
    # Instrument action selection only. Battle outcome, party and event flags are live.
    controller = build/'src/battle_controller_player.c'
    original = controller.read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\n' + original
    for name, body in [('Action', f'BtlController_EmitTwoReturnValues(1,gPilotCase >= {knockout} ? B_ACTION_USE_MOVE : (gPilotCase >= {flee} ? B_ACTION_RUN : B_ACTION_USE_ITEM),0);'),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller.write_text(player)
    try:
        run_cases(build, out, total)
    finally:
        controller.write_text(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[:19]) for _, raw in records]
    print(rows)
    assert len(rows) == (total)
    for i, (row, (_, x, y, stage, before, species, after)) in enumerate(zip(rows, cases), 1):
        assert row[0] == 1 and row[4:8] == [x, y, 0, 0], i
        if args.star:
            assert row[18] == stage, (i, row)
        if args.baseline or not species:
            assert row[8] == 0 and row[13:16] == [before, 1, 0], i
        else:
            assert row[16] == 1 and row[17] == int(i < flee), i
            assert row[8:10] == [2, species & 255] and row[11] == 70, i
            if i >= knockout:
                assert row[12:16] == [1, after, 1, 0], i
            elif i >= flee:
                assert row[12:16] == [4, before, 1, 0], i
            else:
                assert row[12:16] == [7, after, 2, species & 255], i


if __name__ == '__main__':
    main()
