"""Exercise both exits of the Safari field station."""
import argparse
from pathlib import Path
from test_victory_road import run_paths
import test_dewford_journey as driver

ROUTE = 'MAP_HOENN_ROUTE121'
HOUSE = ROUTE + '_SAFARI_ZONE_ENTRANCE'


def paths():
    start = [(ROUTE, 37, 6), ('UP', HOUSE, 14, 13)]
    return [
        start + [('UP', HOUSE, 14, 12), ('DOWN', HOUSE, 14, 13), ('DOWN', ROUTE, 37, 6)],
        start + [('RIGHT', HOUSE, 15, 13), ('DOWN', ROUTE, 37, 6)],
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('stationpre' if args.baseline else 'station')
    out.mkdir(exist_ok=True)
    run_paths(build, out, [[paths()[0][0]]] if args.baseline else paths())
