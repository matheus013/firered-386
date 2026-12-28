"""Check the Ecruteak ridge, a wrong turn, recovery and the return to town in mGBA."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths

TOWN = 'MAP_JOHTO_ECRUTEAK_CITY'
GYM = TOWN + '_GYM'
START = (TOWN, 20, 49)
DELTAS = {'U': ('UP',0,-1), 'D': ('DOWN',0,1), 'L': ('LEFT',-1,0), 'R': ('RIGHT',1,0)}


def walk(path, route):
    _, x, y = path[-1][-3:]
    for leg in route.split():
        key, dx, dy = DELTAS[leg[0]]
        for _ in range(int(leg[1:])):
            x, y = x+dx, y+dy
            path.append((key,GYM,x,y))


def cases(baseline):
    mistake = [START, ('UP',GYM,10,46)]
    walk(mistake,'U6')
    if baseline:
        return [mistake + [('LEFT',GYM,9,40)]]
    mistake.append(('LEFT',GYM,10,43))
    walk(mistake,'U3 D6')
    mistake.append(('DOWN',*START))
    ridge = [START, ('UP',GYM,10,46)]
    walk(ridge,'U14 R3 U8 L8 U10 L1 U10')
    assert ridge[-1][1:] == (GYM,4,4)
    walk(ridge,'D10 R1 D10 R8 D8 L3 D14')
    ridge.append(('DOWN',*START))
    return [mistake,ridge]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/('mist-before' if args.baseline else 'mist-after')
    out.mkdir(exist_ok=True)
    run_paths(build,out,cases(args.baseline),baseline=args.baseline)
