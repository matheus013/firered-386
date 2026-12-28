"""Defeat Raikou in both modes and verify the distinct persistence rules."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_legends import BASEMENT, CHECK, TALK
from test_red_gyarados import BATTLE
from test_sea_routes import run_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('legend-ko-pt' if args.ptbr else 'legend-ko')
    out.mkdir(exist_ok=True)
    hook = '#include "nuzlocke.h"\n#include "event_data.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', CHECK + '            gPilotResult[16] = Nuzlocke_IsActive();\n'),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = '#include "nuzlocke.h"\n#include "game_settings.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = setup.replace('SPECIES_BLASTOISE', 'SPECIES_GROUDON').replace('MOVE_SURF', 'MOVE_EARTHQUAKE')
    setup = driver.replace_once(setup, '    WarpIntoMap();', """    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase == 2 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    Nuzlocke_Start();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""" + ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, [], origin=(BASEMENT, 14, 12))
    controller = build/'src/battle_controller_player.c'
    original = controller.read_text()
    player = original
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,B_ACTION_USE_MOVE,0);'),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller.write_text(player)
    try:
        run_cases(build, out, 2)
    finally:
        controller.write_text(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[:17]) for _, raw in records]
    print(rows)
    assert len(rows) == 2
    for hardcore, row in enumerate(rows):
        assert row[0] == 1 and row[4:8] == [14, 12, 0, 0]
        assert row[8:10] == [2, 243] and row[11:13] == [65, 1]
        assert row[13:17] == [hardcore, 1, 0, hardcore]


if __name__ == '__main__':
    main()
