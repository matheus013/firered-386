"""Climb from Route 112 via both cable stations, then descend to the original spot."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths

ROAD = 'MAP_HOENN_ROUTE112'
PEAK = 'MAP_HOENN_MT_CHIMNEY'
LOW = ROAD + '_CABLE_CAR_STATION'
HIGH = PEAK + '_CABLE_CAR_STATION'


def route():
    steps = [(ROAD, 28, 28)]
    for start, end, outside, x, y in ((LOW, HIGH, PEAK, 17, 37), (HIGH, LOW, ROAD, 28, 28)):
        steps += [('UP', start, 6, h) for h in range(11, 4, -1)]
        steps.append(('UP', end, 6, 4))
        steps += [('DOWN', end, 6, h) for h in range(5, 12)]
        steps.append(('DOWN', outside, x, y))
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('tram-pre' if args.baseline else 'tram')
    out.mkdir(exist_ok=True)
    paths = [route()[:1]] if args.baseline else [
        route(),
        [(ROAD, 29, 28), ('UP', LOW, 7, 11), ('DOWN', ROAD, 29, 28)],
        [(PEAK, 18, 37), ('UP', HIGH, 7, 11), ('DOWN', PEAK, 18, 37)],
    ]
    run_paths(build, out, paths)


if __name__ == '__main__':
    main()
