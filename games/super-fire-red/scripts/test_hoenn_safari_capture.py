"""Enter Hoenn's Safari gate on foot, find a grass encounter and catch with Safari Balls."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_safari import DIR
from test_johto_safari_capture import BATTLE
from test_hoenn_safari import START, SOUTH
from test_sea_routes import run_cases


def route():
    steps = [('DOWN', 'POS', START[0], 3, 5, 0), ('DOWN', 'MAP', SOUTH, 32, 34, 0)]
    x, y = 32, 34
    for segment in ('L7 U1' + ' L3 R3'*28).split():
        key, dx, dy = DIR[segment[0]]
        for _ in range(int(segment[1:])):
            x, y = x + dx, y + dy
            steps.append((key, 'POS', SOUTH, x, y, 0))
    return steps


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'hoenn-safari-capture'
    out.mkdir(exist_ok=True)
    setup = '#include "game_settings.h"\n'+driver.SETUP.replace(
        'VarSet(VAR_REPEL_STEP_COUNT, 60000);',
        'GameSettings_SetLanguage(GAME_LANGUAGE_PTBR); gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = '#include "safari_zone.h"\n' + driver.replace_once(driver.HOOK, anchor, BATTLE+anchor)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, route(), START)
    run_cases(build, out, 1)
    row = bytes.fromhex(re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    assert not row[7] and row[11] == 7 and 0 < row[12] < 30 and row[13] == 2, list(row[:16])
    assert row[9:11] == row[14:16] and any(row[9:11]), list(row[:16])
    print('PASS', list(row[:16]))
