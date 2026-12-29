"""Walk from the Safari station into the reserve and back."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_johto_safari import DIR
from test_victory_road import run_paths
from test_safari_station import HOUSE

SOUTH = 'MAP_HOENN_SAFARI_ZONE_SOUTH'
START = (HOUSE, 3, 4)


def path():
    prefix = 'MAP_HOENN_SAFARI_ZONE_'
    regions = ('NORTHWEST', 'NORTH', 'NORTHEAST', 'SOUTHWEST', 'SOUTH', 'SOUTHEAST')
    steps = [START, ('DOWN', HOUSE, 3, 5), ('DOWN', SOUTH, 32, 34)]
    x, y = 72, 74

    def walk(segments):
        nonlocal x, y
        for token in segments.split():
            key, dx, dy = DIR[token[0]]
            for _ in range(int(token[1:])):
                x += dx
                y += dy
                area = prefix + regions[x//40 + 3*(y//40)]
                steps.append((key, area, x%40, y%40))

    walk('L13 U15 R2 U2 R25 U18')
    walk('D17 L32 U8 R1 U1 R5 U2 R2 U2 R7 U4')
    walk('D3 L3 D1 L4 D2 L2 D2 L7 D3 L7 U1 L4 U2 L9 D1 L4')
    assert (x, y) == (29, 48)
    steps += [('UP', prefix+'REST_HOUSE', 4, 8), ('DOWN', prefix+'SOUTHWEST', 29, 8)]
    walk('R8 U1 R10 D3 R9 D16 L2 D1 L4 D1 L4 D2 L2 D4 L1 D2 L23 U1 L4 U2 L4 U2 L4 U32')
    walk('D25 R3 D1 R2 D4 R6 D3 R14 D2 R2 D2 R11 U1 R3 U2 R20 D1 R3')
    assert (x, y) == (72, 74)
    steps += [('UP', HOUSE, 2, 5), ('UP', HOUSE, 2, 4)]
    assert {prefix + region for region in regions} <= {step[1] for step in steps[1:]}
    return steps


CHECK = """
        if (GetMoney(&gSaveBlock1Ptr->money) != 10000)
            gPilotResult[7] = 9;
        if (sCoastIndex >= 2 && sCoastIndex < ARRAY_COUNT(sCoastSteps)-2)
        {
            if (!GetSafariZoneFlag() || gNumSafariBalls != 30 ||
                !gSafariZoneStepCounter || gSafariZoneStepCounter > 600 ||
                (sCoastIndex > 300 && gSafariZoneStepCounter > 340))
                gPilotResult[7] = 10;
        }
        else if (GetSafariZoneFlag() || gNumSafariBalls || gSafariZoneStepCounter)
            gPilotResult[7] = 11;
"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('reserve-pre' if args.baseline else 'reserve')
    out.mkdir(exist_ok=True)
    marker = '        if (++sCoastIdle < 30) return;'
    hook = '#include "money.h"\n#include "safari_zone.h"\n'
    hook += driver.replace_once(driver.HOOK, marker, marker+CHECK)
    setup = '#include "money.h"\n' + driver.SETUP.rstrip().removesuffix('}') + '    SetMoney(&gSaveBlock1Ptr->money, 10000);\n}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        print(len(path()) - 1, 'steps')
        run_paths(build, out, [[START]] if args.baseline else [path()], checkpoints=True)
