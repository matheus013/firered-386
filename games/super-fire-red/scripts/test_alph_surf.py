"""Reach both western Alph clearings continuously from Route 33 and return with Surf."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_alph import KEYS, ALPH, UNION
from test_union_cave import F1, START
from test_victory_road import run_paths


def path():
    steps = [START,('UP',F1,31,45)]
    def walk(sequence, surf=0):
        room,x,y = steps[-1][1:4]
        for part in sequence.split():
            key,dx,dy = KEYS[part[0]]
            for _ in range(int(part[1:])):
                x,y = x+dx,y+dy
                steps.append((key,room,x,y,surf))

    walk('U6 L22 U9')
    steps.append(('RIGHT',UNION,9,22))
    walk('D3 R4 U3')
    walk('U3 R8 U3',1)
    walk('U11 L8 D6 L10 D2')
    steps.append(('DOWN',ALPH,14,37))
    walk('L2 R2')
    steps.append(('UP',UNION,3,13))
    walk('U2 R10 U6 L3 U2 L7')
    steps.append(('DOWN',ALPH,13,26))
    walk('L2 R2')
    steps.append(('UP',UNION,3,3))
    walk('R7 D2 R11 D10')
    walk('D4 L8 D2',1)
    walk('D4 L4 U2')
    steps.append(('UP',F1,10,30))
    walk('L1 D9 R22 D6')
    steps.append(('DOWN',*START))
    return steps


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build==driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'alph-surf'
    out.mkdir(exist_ok=True)
    run_paths(build,out,[path()])
    print('PASS',len(path())-1,'commands')

