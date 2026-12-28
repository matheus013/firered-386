"""mGBA checks for the three early gyms. Pass a disposable compiled game copy."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

from test_eastern_gyms import walk

ROUTES = [
    (('MAP_HOENN_RUSTBORO_CITY', 27, 20), (5, 19),
     'UUUUUUUUUUULLLUUUURRURDDLLLDDDRRRDDDDDDDDDDDR'),
    (('MAP_HOENN_DEWFORD_TOWN', 8, 18), (5, 27),
     'UUUUURRRURRRUUUUUUURUUUUUUUUULLLLLLLLUDRRRRRRRRDDDDDDDDDDLDDDDDDDLLLLDLDDDD'),
    # Visit all four switches, including the two on the way back.
    (('MAP_HOENN_MAUVILLE_CITY', 8, 6), (4, 20),
     'UUUUULLLLRRRRUUUUUULRUUUUUURDDDDDDRRRDDDLLLLDDDDDDDDR'),
]


def paths(baseline):
    cases = []
    for start, (x, y), directions in ROUTES:
        path = [start]
        if not baseline:
            path.append(('UP', start[0] + '_GYM', x, y))
            walk(path, directions)
            assert path[-1][2:] == (x + 1, y)
            path.append(('DOWN', *start))
        cases.append(path)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'early-gyms'
    out.mkdir(exist_ok=True)
    run_paths(build, out, paths(args.baseline), baseline=args.baseline)


if __name__ == '__main__':
    main()
