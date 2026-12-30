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
            if (gPilotCase == 3 || gPilotCase == 5)
            {
                gSafariZoneStepCounter = gPilotCase == 3 ? 1 : 0;
                SafariZoneTakeStep();
            }
            else if (gPilotCase != 1)
            {
                gNumSafariBalls = 0;
                gBattleOutcome = gPilotCase == 6 ? B_OUTCOME_MON_FLED : gPilotCase == 2 ? B_OUTCOME_NO_SAFARI_BALLS : B_OUTCOME_CAUGHT;
                CB2_EndSafariBattle();
            }
        }
        else if (GetSafariZoneFlag() || gNumSafariBalls || gSafariZoneStepCounter)
            gPilotResult[7] = 2;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    region = parser.add_mutually_exclusive_group()
    region.add_argument('--kanto', action='store_true')
    region.add_argument('--hoenn', action='store_true')
    region.add_argument('--lodge', action='store_true', help='Start inside the Hoenn rest house')
    args = parser.parse_args()
    build = args.build.resolve()
    start, court, x, y = START, COURT, 14, 8
    if args.kanto:
        start = ('MAP_SAFARI_ZONE_CENTER', 26, 30)
        court, x, y = 'MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE', 4, 5
    if args.hoenn or args.lodge:
        start = ('MAP_HOENN_SAFARI_ZONE_SOUTH', 32, 34)
        if args.lodge:
            start = ('MAP_HOENN_SAFARI_ZONE_REST_HOUSE', 4, 6)
        court, x, y = 'MAP_HOENN_ROUTE121_SAFARI_ZONE_ENTRANCE', 3, 4
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('kanto-exit' if args.kanto else 'lodge-exit' if args.lodge else 'hoenn-exit' if args.hoenn else 'safari-exit')
    if args.ptbr:
        out = out.with_name(out.name + '-ptbr')
    out.mkdir(exist_ok=True)
    # Fuchsia has an additional attendant dialogue and automatic steps.
    key, target_y = ('DOWN', y+1) if args.kanto else ('UP', y-1)
    path = [(key, 'MAP', court, x, y, 0), (key, 'POS', court, x, target_y, 0)]
    hook = '#include "safari_zone.h"\n'
    anchor = '        if (++sCoastIdle < 30) return;'
    hook += driver.replace_once(driver.HOOK, anchor, anchor + EXIT)
    # Dismiss the time limit and last-ball notices after returning to the field.
    anchor = '    if (step->surfing && !surf)'
    hook = driver.replace_once(hook, anchor, '''    if (sCoastIndex == 1 && gPilotCase == 1 && !arrived
        && (group != MAP_GROUP(MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE) || map != MAP_NUM(MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE)))
    {
        if (sCoastFrames == 35) gPilotShot = 40;
        if (sCoastFrames == 90) gPilotShot = 41;
        if (sCoastFrames == 2) gPilotKeys = START_BUTTON;
        if (sCoastFrames == 45 || (sCoastFrames > 95 && sCoastFrames % 8 == 0))
            gPilotKeys = A_BUTTON;
        return;
    }
    if (!field && !gPaletteFade.active)
    {
        if (sCoastFrames == 60 || sCoastFrames == 100 || sCoastFrames == 140 || sCoastFrames == 210)
            gPilotShot = sCoastFrames;
        gPilotKeys = sCoastFrames % 8 < 3 ? A_BUTTON : 0;
        return;
    }
''' + anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(
        driver.SETUP, '    WarpIntoMap();',
        f'    GameSettings_SetLanguage({int(args.ptbr)});\n    WarpIntoMap();')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, path, start)
    run_cases(build, out, 6)
    rows = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert [i for i, _ in rows] == [str(i) for i in range(1, 7)], rows
    for case, raw in rows:
        row = bytes.fromhex(raw)
        assert row[:2] == bytes([3, 0]) and row[4:8] == bytes([x, target_y, 0, 0]), (case, list(row[:8]))
    print('PASS regional retirement, timeout, both last-ball outcomes, counter reset and movement')


if __name__ == '__main__':
    main()
