"""Exercise the Celebi shrine and radio in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_red_gyarados import BATTLE
from test_johto_legends import TALK
from test_sea_routes import run_cases

# Initial masks: bit 0 is the signal and bit 1 is capture.
SHRINE = ('MAP_JOHTO_ILEX_FOREST', 32, 37)
RADIO = ('MAP_JOHTO_TOHJO_FALLS_GIOVANNI_ROOM', 5, 6)
CASES = [
    (*SHRINE, 1, 251, 3),
    (*RADIO, 0, 0, 1),
    (*SHRINE, 0, 0, 0),
    (*SHRINE, 3, 0, 3),
    (*RADIO, 0, 0, 0),  # radio takeover unresolved
    (*RADIO, 1, 0, 1),
    (*RADIO, 3, 0, 3),
    (*SHRINE, 1, 251, 1),  # flee
]

CHECK = """
            int i;
            for (i = 0; i < 2; i++)
                if (FlagGet(FLAG_0x8F7 + i)) gPilotResult[13] |= 1 << i;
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
    out = build / ('forest-pre' if args.baseline else 'forest-pt' if args.ptbr else 'forest-post')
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
    for (i = 0; i < 2; i++)
        if (mask & (1 << i)) FlagSet(FLAG_0x8F7 + i);
    VarSet(VAR_0x402D, gPilotCase == 5 ? 2 : 3);
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""" + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [])
    # Instrument action selection only. Battle outcome, party and event flags are live.
    controller = build/'src/battle_controller_player.c'
    original = controller.read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\n' + original
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase == 8 ? B_ACTION_RUN : B_ACTION_USE_ITEM,0);'),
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
    rows = [list(bytes.fromhex(raw)[:16]) for _, raw in records]
    print(rows)
    assert len(rows) == (2 if args.baseline else len(CASES))
    for i, (row, (_, x, y, before, species, after)) in enumerate(zip(rows, CASES), 1):
        assert row[0] == 1 and row[4:8] == [x, y, 0, 0], i
        if args.baseline or not species:
            assert row[8] == 0 and row[13:16] == [before if args.baseline else after, 1, 0], i
        else:
            assert row[8:10] == [2, species] and row[11] == 70, i
            assert row[12:16] == ([4, before, 1, 0] if i == 8 else [7, after, 2, species]), i


if __name__ == '__main__':
    main()
