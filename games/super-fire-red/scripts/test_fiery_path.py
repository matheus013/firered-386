"""Walk through Fiery Path between the two Route 112 entrances."""
import argparse
from pathlib import Path
from test_victory_road import run_paths
import test_dewford_journey as driver

ROUTE = 'MAP_HOENN_ROUTE112'
HOUSE = 'MAP_HOENN_FIERY_PATH'


def paths():
    return [[(ROUTE, 11, 37), ('UP', HOUSE, 26, 36), ('DOWN', ROUTE, 11, 37)],
            [(ROUTE, 22, 11), ('UP', HOUSE, 26, 4), ('DOWN', ROUTE, 22, 11)]]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('fierypre' if args.baseline else 'fiery')
    out.mkdir(exist_ok=True)
    run_paths(build, out, [[paths()[0][0]]] if args.baseline else paths())
