"""Follow the corridor through both doors, then retrace each route in mGBA."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

RUINS = [('DESERT_RUINS',111,29,88), ('ISLAND_CAVE',105,9,21), ('ANCIENT_TOMB',120,7,56)]


def walk(name, route, x, y, baseline):
    road = f'MAP_HOENN_ROUTE{route}'
    chamber = 'MAP_HOENN_' + name
    path = [(road,x,y)]
    if not baseline:
        path += [('UP',chamber,8,i) for i in range(29,20,-1)]
        path += [('UP',chamber,8,i) for i in range(11,7,-1)]
        path += [('DOWN',chamber,8,i) for i in range(9,12)]
        path += [('DOWN',chamber,8,i) for i in range(21,30)]
        path += [('DOWN',road,x,y)]
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('regis-pre' if args.baseline else 'regis-doors')
    out.mkdir(exist_ok=True)
    paths = [walk(*r, args.baseline) for r in RUINS]
    if not args.baseline:
        # Verify the narrow landing on Route 105 from open water.
        road = 'MAP_HOENN_ROUTE105'
        paths.append([(road, 9, 24, 1), ('UP', road, 9, 23, 1),
                      ('UP', road, 9, 22), ('UP', road, 9, 21)] + paths[1][1:])
    run_paths(build, out, paths)
