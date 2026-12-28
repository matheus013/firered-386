"""Exercise the Trick House, the scroll and both return paths."""
import argparse
from pathlib import Path
from test_victory_road import run_paths
import test_dewford_journey as driver

ROUTE = 'MAP_HOENN_ROUTE110'
HOUSE = ROUTE + '_TRICK_HOUSE_ENTRANCE'
MAZE = ROUTE + '_TRICK_HOUSE_PUZZLE1'


def paths():
    return [
        [(ROUTE, 11, 67), ('UP', HOUSE, 5, 7), ('UP', HOUSE, 5, 6),
         ('DOWN', HOUSE, 5, 7), ('DOWN', ROUTE, 11, 67)],
        [(HOUSE, 5, 2), ('UP', MAZE, 0, 21), ('UP', MAZE, 0, 20),
         ('DOWN', MAZE, 0, 21), ('DOWN', HOUSE, 5, 2)],
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('trickpre' if args.baseline else 'trick')
    out.mkdir(exist_ok=True)
    run_paths(build, out, [[paths()[0][0]]] if args.baseline else paths())
