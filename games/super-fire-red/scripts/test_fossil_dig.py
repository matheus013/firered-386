"""Exercise the fossil dig and both tunnel exits on a disposable build."""
import argparse
from pathlib import Path
from test_victory_road import run_paths
import test_dewford_journey as driver

HOUSE = 'MAP_HOENN_ROUTE114_FOSSIL_MANIACS_HOUSE'
TUNNEL = 'MAP_HOENN_ROUTE114_FOSSIL_MANIACS_TUNNEL'
DESERT = 'MAP_HOENN_DESERT_UNDERPASS'


def paths():
    return [
        [(HOUSE, 4, 3), ('UP', HOUSE, 4, 2), ('UP', TUNNEL, 6, 25),
         ('UP', TUNNEL, 6, 24), ('DOWN', TUNNEL, 6, 25), ('DOWN', HOUSE, 4, 2)],
        [(TUNNEL, 7, 24), ('DOWN', TUNNEL, 7, 25), ('DOWN', HOUSE, 4, 2)],
        [(TUNNEL, 6, 3), ('UP', DESERT, 10, 12), ('UP', DESERT, 10, 11),
         ('DOWN', DESERT, 10, 12), ('DOWN', TUNNEL, 6, 3)],
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('digpre' if args.baseline else 'dig')
    out.mkdir(exist_ok=True)
    run_paths(build, out, [[paths()[0][0]]] if args.baseline else paths())
