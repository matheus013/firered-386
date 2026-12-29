"""Walk from Mahogany to the Olivine ferry via Routes 42, 38 and 39."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_whirl import KEYS


def west():
    path = [('MAP_JOHTO_MAHOGANY_TOWN', 15, 11)]

    def walk(route):
        room, x, y = path[-1] if len(path) == 1 else path[-1][1:4]
        for leg in route.split():
            key, dx, dy = KEYS[leg[0].upper()]
            for _ in range(int(leg[1:])):
                x, y = x + dx, y + dy
                path.append((key, room, x, y, int(leg[0].islower())))

    walk('L9 U1 L6')
    path.append(('LEFT', 'MAP_JOHTO_ROUTE42', 75, 9, 0))
    walk('L8 D1 L7 D1 L2 l8 d1 l6 L11 D1 L1 l2 d1 l8 u1 l2 u1 L7 U1 L4 U1')
    path.append(('LEFT', 'MAP_JOHTO_GATE_ECRUTEAK_CITY_ROUTE42', 11, 5, 0))
    walk('L10')
    path.append(('LEFT', 'MAP_JOHTO_ECRUTEAK_CITY', 55, 42, 0))
    walk('L32 U1 L9 U4 L5 U2')
    path.append(('LEFT', 'MAP_JOHTO_GATE_ECRUTEAK_CITY_ROUTE38', 11, 5, 0))
    walk('L10')
    path.append(('LEFT', 'MAP_JOHTO_ROUTE38', 43, 16, 0))
    walk('L6 U3 L24 U3 L12 D10 L1')
    path.append(('LEFT', 'MAP_JOHTO_ROUTE39', 39, 20, 0))
    walk('L11 D10 L1 D2 L2 D21')
    path.append(('DOWN', 'MAP_JOHTO_OLIVINE_CITY', 19, 0, 0))
    walk('D22 L1 D2 L1 D3 L1 D1 L4 D11 R7 D5 R10 D2 R3')
    boarding = len(path)
    path.append(('RIGHT', 'MAP_HOENN_LILYCOVE_CITY_HARBOR', 8, 11, 0))
    return path, boarding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'west'
    out.mkdir(exist_ok=True)
    path, boarding = west()
    anchor = '    if (arrived && field && surf == step->surfing)'
    keys = """
    if (sCoastIndex == BOARDING && !arrived)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_RIGHT;
        if (sCoastFrames == 30 || (sCoastFrames > 200 && sCoastFrames % 15 == 0)) gPilotKeys = A_BUTTON;
        return;
    }
"""
    hook = driver.replace_once(driver.HOOK, anchor, keys.replace('BOARDING', str(boarding)) + anchor)
    setup = driver.SETUP.rstrip().removesuffix('}') + """
    VarSet(VAR_0x40FC, 4);
    FlagSet(FLAG_SYS_GAME_CLEAR);
}
"""
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True)


if __name__ == '__main__':
    main()
