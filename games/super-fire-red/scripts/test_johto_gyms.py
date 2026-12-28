"""mGBA entrance and return checks for every Johto gym. Use a disposable build."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths

DOORS = [
    ('VIOLET_CITY', 23, 37, 9, 19),
    ('AZALEA_TOWN', 23, 25, 11, 44),
    ('GOLDENROD_CITY', 39, 14, 9, 22),
    ('ECRUTEAK_CITY', 20, 49, 10, 46),
    ('OLIVINE_CITY', 11, 28, 8, 20),
    ('CIANWOOD_CITY', 15, 45, 10, 15),
    ('MAHOGANY_TOWN', 10, 20, 12, 28),
    ('BLACKTHORN_CITY', 24, 27, 20, 58),
]


def paths(baseline):
    cases = []
    for city, x, y, ix, iy in DOORS:
        start = ('MAP_JOHTO_' + city, x, y)
        gym = start[0] + '_GYM'
        # Olivine has an open centre aisle. Other gyms have dedicated puzzle tests.
        if city == 'OLIVINE_CITY' and not baseline:
            cases.append([start, *(('UP', gym, ix, y) for y in range(iy, 4, -1)),
                          *(('DOWN', gym, ix, y) for y in range(6, iy+1)),
                          ('DOWN', *start)])
            continue
        cases.append([start] if baseline else [
            start, ('UP', gym, ix, iy), ('UP', gym, ix, iy - 1),
            ('DOWN', gym, ix, iy), ('DOWN', *start)])
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('gyms-before' if args.baseline else 'gyms-after')
    out.mkdir(exist_ok=True)
    run_paths(build, out, paths(args.baseline), baseline=args.baseline)
