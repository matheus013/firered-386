"""Exercise the Mew event, mansion diary and ferry in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_red_gyarados import BATTLE
from test_johto_legends import TALK

TALK = TALK.replace('DPAD_UP;', '(gPilotCase == 2 || gPilotCase == 5) ? DPAD_DOWN : DPAD_UP;').replace(
    'if (sCoastFrames > 360', '''if (gPilotCase == 2 && sCoastFrames == 550) gPilotShot = 30;
        if (gPilotCase == 2 && sCoastFrames == 680) gPilotShot = 31;
        if (sCoastFrames > 360''').replace('sCoastFrames < 560', 'sCoastFrames < 800')
from test_sea_routes import run_cases

HARBOR = ('MAP_HOENN_SLATEPORT_CITY_HARBOR',16,12)
DIARY = ('MAP_POKEMON_MANSION_3F',8,15)
GROVE = ('MAP_HOENN_FARAWAY_ISLAND_INTERIOR',13,17)
CASES = [
    (*HARBOR, 0, 0, 0),
    (*DIARY, 0, 0, 1),
    (*GROVE, 1, 151, 2),
    (*GROVE, 2, 0, 2),
    (*DIARY, 2, 0, 2),
    (*GROVE, 1, 151, 1),
]

CHECK = """
            if (FlagGet(FLAG_SYS_SPECIAL_WILD_BATTLE)) gPilotResult[7] = 7;
            gPilotResult[13] = VarGet(VAR_0x406D);
            gPilotResult[14] = gPlayerPartyCount;
            gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
            gPilotResult[16] = GetMonData(&gPlayerParty[1], MON_DATA_MODERN_FATEFUL_ENCOUNTER);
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
    out = build / ('mew-pre' if args.baseline else 'mew-pt' if args.ptbr else 'mew-post')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    starts, rows = [], []
    for i, (name, x, y, flags, *_) in enumerate(CASES[:2] if args.baseline else CASES, 1):
        starts.append(f'case {i}: SetWarpDestination(MAP_GROUP({name}), MAP_NUM({name}), -1, {x}, {y}); mask = {flags}; break;')
        rows.append(f'{{0, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, 0, 1}}')
    hook = hook.replace('COAST_STEPS', ',\n'.join(rows))
    hook = hook.replace('step = &sCoastSteps[sCoastIndex]', 'step = &sCoastSteps[gPilotCase - 1]')
    hook = hook.replace('++sCoastIndex == ARRAY_COUNT(sCoastSteps)', '++sCoastIndex == 1')
    setup = '#include "game_settings.h"\n#include "item.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    anchor = next(line for line in setup.splitlines() if 'SetWarpDestination(' in line)
    setup = driver.replace_once(setup, anchor, """
    int mask = 0;
    switch (gPilotCase) {
    """ + '\n'.join(starts) + """
    }
    VarSet(VAR_0x406D, mask);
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
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase == 6 ? B_ACTION_RUN : B_ACTION_USE_ITEM,0);'),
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
    rows = [list(bytes.fromhex(raw)[:17]) for _, raw in records]
    print(rows)
    assert len(rows) == (2 if args.baseline else len(CASES))
    for i, (row, (_, x, y, before, species, after)) in enumerate(zip(rows, CASES), 1):
        assert row[0] == 1 and row[4:8] == [x, y, 0, 0], i
        if args.baseline or not species:
            assert row[8] == 0 and row[13:16] == [before if args.baseline else after, 1, 0], i
        else:
            assert row[8:10] == [2, species] and row[11] == 70, i
            if i == 3:
                assert row[16] == 1
            assert row[12:16] == ([4, before, 1, 0] if i == 6 else [7, after, 2, species]), i


if __name__ == '__main__':
    main()
