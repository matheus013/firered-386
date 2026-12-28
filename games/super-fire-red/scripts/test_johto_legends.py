"""Run isolated Johto legend encounters in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_red_gyarados import BATTLE
from test_sea_routes import run_cases

# Map, player location, captured flags on arrival, species, expected flags.
BASEMENT = 'MAP_JOHTO_BURNED_TOWER_B1F'
ROOF = 'MAP_JOHTO_TIN_TOWER_ROOF_DAY'
CHAMBER = 'MAP_JOHTO_WHIRL_ISLANDS_LUGIA_CHAMBER'
CASES = [
    (BASEMENT, 14, 12, 0, 243, 1),
    (BASEMENT, 16, 12, 1, 244, 3),
    (BASEMENT, 18, 12, 3, 245, 7),
    (ROOF, 10, 10, 7, 250, 15),
    (CHAMBER, 29, 21, 7, 249, 23),
    (ROOF, 10, 10, 3, 0, 3),
    (CHAMBER, 29, 21, 6, 0, 6),
    (BASEMENT, 14, 12, 1, 0, 1),
    (BASEMENT, 14, 12, 0, 243, 0),  # flee
]

TALK = """
    if (sCoastFrames < 560)
    {
        if (!gPilotResult[8])
        {
            if (sCoastFrames == 30) gPilotShot = 20;
            if (sCoastFrames == 45) gPilotKeys = DPAD_UP;
            if (sCoastFrames == 75 || sCoastFrames == 270) gPilotKeys = A_BUTTON;
        }
        if (sCoastFrames == 215) gPilotShot = gPilotResult[8] ? 22 : 21;
        if (sCoastFrames > 360 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
CHECK = """
            int i;
            for (i = 0; i < 5; i++)
                if (FlagGet(FLAG_0x8F0 + i)) gPilotResult[13] |= 1 << i;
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
    out = build / ('tower-pre' if args.baseline else 'tower-pt' if args.ptbr else 'tower-post')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    starts, rows = [], []
    for i, (name, x, y, flags, *_) in enumerate(CASES, 1):
        starts.append(f'case {i}: SetWarpDestination(MAP_GROUP({name}), MAP_NUM({name}), -1, {x}, {y}); mask = {flags}; break;')
        rows.append(f'{{0, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, 0, 1}}')
    hook = hook.replace('COAST_STEPS', ',\n'.join(rows))
    hook = hook.replace('step = &sCoastSteps[sCoastIndex]', 'step = &sCoastSteps[gPilotCase - 1]')
    hook = hook.replace('++sCoastIndex == ARRAY_COUNT(sCoastSteps)', '++sCoastIndex == 1')
    setup = '#include "game_settings.h"\n#include "item.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    anchor = next(line for line in setup.splitlines() if 'SetWarpDestination(' in line)
    setup = driver.replace_once(setup, anchor, """
    int mask = 0, i;
    switch (gPilotCase) {
    """ + '\n'.join(starts) + """
    }
    for (i = 0; i < 5; i++)
        if (mask & (1 << i)) FlagSet(FLAG_0x8F0 + i);
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""" + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [])
    # Instrument action selection only. Battle outcome, party and event flags are live.
    controller = build/'src/battle_controller_player.c'
    original = controller.read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\n' + original
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase == 9 ? B_ACTION_RUN : B_ACTION_USE_ITEM,0);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller.write_text(player)
    try:
        run_cases(build, out, 5 if args.baseline else len(CASES))
    finally:
        controller.write_text(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[:16]) for _, raw in records]
    print(rows)
    assert len(rows) == (5 if args.baseline else len(CASES))
    for i, (row, (_, x, y, before, species, after)) in enumerate(zip(rows, CASES), 1):
        assert row[0] == 1 and row[4:8] == [x, y, 0, 0], i
        if args.baseline or not species:
            assert row[8] == 0 and row[13:16] == [before, 1, 0], i
        else:
            assert row[8:10] == [2, species] and row[11] == (70 if species >= 249 else 65), i
            assert row[12:16] == ([4, before, 1, 0] if i == 9 else [7, after, 2, species]), i


if __name__ == '__main__':
    main()
