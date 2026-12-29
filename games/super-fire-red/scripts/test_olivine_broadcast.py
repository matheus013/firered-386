"""Reach Goldenrod's DJ from the Olivine landing using the Route 35 Cut tree."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_relay import HOST
from test_rocket_radio import ROUTES, plan
from test_victory_road import run_paths
from test_whirl import KEYS


def johto():
    path = [('MAP_JOHTO_OLIVINE_CITY', 32, 46)]

    def walk(route):
        room, x, y = path[-1] if len(path) == 1 else path[-1][1:4]
        for leg in route.split():
            key, dx, dy = KEYS[leg[0]]
            for _ in range(int(leg[1:])):
                x, y = x + dx, y + dy
                path.append((key, room, x, y, 0))

    walk('L3 U2 L10 U5 L7 U9 R8 U29')
    path.append(('UP', 'MAP_JOHTO_ROUTE39', 26, 53, 0))
    walk('U15 R3 U2 R1 U3 R3 U10 R6')
    path.append(('RIGHT', 'MAP_JOHTO_ROUTE38', 0, 23, 0))
    walk('R4 U13 R9 D3 R24 D3 R5')
    path.append(('RIGHT', 'MAP_JOHTO_GATE_ECRUTEAK_CITY_ROUTE38', 1, 5, 0))
    walk('R10')
    path.append(('RIGHT', 'MAP_JOHTO_ECRUTEAK_CITY', 8, 35, 0))
    walk('D2 R6 D14 R18 D1 R1 D2')
    path.append(('DOWN', 'MAP_JOHTO_ROUTE37', 17, 11, 0))
    walk('D10 L2 D19')
    path.append(('DOWN', 'MAP_JOHTO_ROUTE36', 37, 0, 0))
    walk('D6 R1 D12 R1 D9 L24 D2')
    path.append(('DOWN', 'MAP_JOHTO_ROUTE35', 31, 0, 0))
    walk('D1 L1 D4 R1 D4 L12 D16 R6 D13 L9 D9 L3')
    path.append(('DOWN', 'MAP_JOHTO_GATE_GOLDENROD_CITY_ROUTE35', 7, 2, 0))
    walk('D7')
    path.append(('DOWN', 'MAP_JOHTO_GOLDENROD_CITY', 33, 8, 0))
    walk('D15 L17')
    start, legs = ROUTES['radio']
    assert path[-1][1:4] == start
    for key, _, room, x, y, surf in plan(start, legs):
        path.append((key, room, x, y, surf))
        if (room, x, y) == HOST:
            break
    assert path[-1][1:4] == HOST
    return path


CUT = """
    if (group == MAP_GROUP(MAP_JOHTO_ROUTE35) && map == MAP_NUM(MAP_JOHTO_ROUTE35)
        && x == 31 && y == 5 && !arrived && (sCoastFrames < 200 || !field))
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 30 || (sCoastFrames > 200 && sCoastFrames % 9 < 3)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 320) gPilotShot = 97;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build/'broadcast'
    out.mkdir(exist_ok=True)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, CUT + anchor)
    hook = driver.replace_once(hook, 'sCoastIdle < 30', 'sCoastIdle < 18')
    setup = driver.SETUP.rstrip().removesuffix('}') + """
    FlagSet(FLAG_BADGE02_GET);
    SetMonMoveSlot(&gPlayerParty[0], MOVE_CUT, 1);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
}
"""
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [johto()], checkpoints=True)


if __name__ == '__main__':
    main()
