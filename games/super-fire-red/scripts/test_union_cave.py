"""Walk from Route 33 into both Union Cave basements with Surf, then back."""
from pathlib import Path
import argparse
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_ROUTE33', 27, 18)
F1, B1, B2 = ('MAP_JOHTO_UNION_CAVE_'+name for name in ('1F', 'B1F', 'B2F'))
DIR = {'U':('UP',0,-1), 'L':('LEFT',-1,0), 'D':('DOWN',0,1), 'R':('RIGHT',1,0)}


def route(baseline):
    steps = [('UP', 'MAP', F1, 31, 45, 0)]

    def walk(sequence, surf=0):
        _, _, area, x, y, _ = steps[-1]
        for leg in sequence.split():
            key, dx, dy = DIR[leg[0]]
            for _ in range(int(leg[1:])):
                x,y = x+dx,y+dy
                mode = 'SURF' if surf and not steps[-1][-1] else 'POS'
                steps.append((key, mode, area, x, y, surf))

    def ladder(key, area, x, y):
        steps.append((key, 'MAP', area, x, y, 0))

    walk('U6 L22 U9')
    if baseline:
        ladder('RIGHT', F1, 10, 30)
        walk('L1')
    else:
        ladder('RIGHT', B1, 9, 22)
        walk('D3 R4 L4 U2')
        ladder('UP', F1, 10, 30)
        walk('L1')
    walk('D11 L1')
    walk('D4 L2', 1)
    walk('D1')
    if baseline:
        ladder('DOWN', F1, 6, 47)
    else:
        ladder('DOWN', B1, 2, 41)
        walk('R1')
        walk('R14', 1)
        walk('R6')
        ladder('DOWN', B2, 7, 3)
        walk('D2')
        walk('D4 R6 D9 L5', 1)
        walk('L3 D16')
        walk('R10', 1)
        walk('L9', 1)
        walk('L1 U16 R2')
        walk('R6 U9 L6 U3', 1)
        walk('U2')
        ladder('UP', B1, 23, 42)
        walk('U1 L5')
        walk('L14', 1)
        walk('L1')
        ladder('LEFT', F1, 6, 47)
    walk('U1')
    walk('U1 R2 U3', 1)
    walk('U3 R23 D6')
    ladder('DOWN', *START)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').is_file() or driver.ACTIVE:
        parser.error('Use a disposable compiled build with DEWFORD_ACTIVE unset')
    out = build/('union-before' if args.baseline else 'union-after')
    out.mkdir(exist_ok=True)
    steps = route(args.baseline)
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Missing mGBA result')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [27,18,0]:
        raise RuntimeError((done, list(row[2:8]), steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Union Cave round trip',len(steps),'commands',len(shots),'captures')


if __name__ == '__main__':
    main()
