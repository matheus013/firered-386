"""Test regional retirement, time limit and simulated last-ball outcomes in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_SAFARI_ZONE_LOW_MID', 18, 29)
COURT = 'MAP_JOHTO_SAFARI_ZONE_ENTERANCE'
EXIT = """
        if (sCoastIndex == 0)
        {
            EnterSafariMode();
            if (gPilotCase == 1)
                ScriptContext_SetupScript(SafariZone_EventScript_Exit);
            else if (gPilotCase == 3)
            {
                gSafariZoneStepCounter = 1;
                SafariZoneTakeStep();
            }
            else
            {
                gNumSafariBalls = 0;
                gBattleOutcome = gPilotCase == 2 ? B_OUTCOME_NO_SAFARI_BALLS : B_OUTCOME_CAUGHT;
                CB2_EndSafariBattle();
            }
        }
        else if (GetSafariZoneFlag() || gNumSafariBalls || gSafariZoneStepCounter)
            gPilotResult[7] = 2;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--hoenn', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    start, court, x, y = START, COURT, 14, 8
    if args.hoenn:
        start = ('MAP_HOENN_SAFARI_ZONE_SOUTH', 32, 34)
        court, x, y = 'MAP_HOENN_ROUTE121_SAFARI_ZONE_ENTRANCE', 3, 4
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('hoenn-exit' if args.hoenn else 'safari-exit')
    out.mkdir(exist_ok=True)
    path = [('UP', 'MAP', court, x, y, 0), ('UP', 'POS', court, x, y-1, 0)]
    hook = '#include "safari_zone.h"\nextern const u8 SafariZone_EventScript_Exit[];\n'
    anchor = '        if (++sCoastIdle < 30) return;'
    hook += driver.replace_once(driver.HOOK, anchor, anchor + EXIT)
    # Dismiss the time limit and last-ball notices after returning to the field.
    anchor = '    if (step->surfing && !surf)'
    hook = driver.replace_once(hook, anchor, '''    if (!field && !gPaletteFade.active)
    {
        gPilotKeys = sCoastFrames % 8 < 3 ? A_BUTTON : 0;
        return;
    }
''' + anchor)
    with patch.object(driver, 'HOOK', hook):
        driver.instrument(build, path, start)
    run_cases(build, out, 4)
    rows = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert [i for i, _ in rows] == ['1', '2', '3', '4'], rows
    for case, raw in rows:
        row = bytes.fromhex(raw)
        assert row[:2] == bytes([3, 0]) and row[4:8] == bytes([x, y-1, 0, 0]), (case, list(row[:8]))
    print('PASS regional retirement, timeout, both last-ball outcomes, counter reset and movement')


if __name__ == '__main__':
    main()
