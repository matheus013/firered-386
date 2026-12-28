"""Sail to all four Route 41 Whirl Islands entrances in one mGBA session."""
import argparse
from pathlib import Path
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases
from test_victory_road import run_paths

SEA = 'MAP_JOHTO_ROUTE41'
FIRST = 'MAP_JOHTO_WHIRL_ISLANDS_1F'
START = (SEA,28,79)
KEYS = {'U':('UP',0,-1),'D':('DOWN',0,1),'R':('RIGHT',1,0),'L':('LEFT',-1,0)}

# Lowercase directions are travelled on Surf. Uppercase ones are on land.
LEGS = [
    ((56,77),(51,54),'R2 r3 d1 r18 d1 r11 u7 l4 d3 L2'),
    ((21,65),(7,53),'R1 r2 u3 r2 u9 l1 u6 l2 u1 l3 u1 l13 d1 l1 d1 l2 d1 l7 d1 l1 d3 l1 d1 l5 L4'),
    ((13,38),(8,15),'R3 r7 u1 r1 u2 r1 u1 r1 u5 l1 u6 l1 u2 l2 u5 l4 u1 l13 u2 U2'),
    ((48,39),(39,14),'R1 D1 R2 D1 d1 r23 d1 r1 d2 r1 d1 r7 u2 U4'),
    ((28,79),None,'D2 R1 D1 R1 D1 d1 r1 d1 r1 d9 l8 d2 l1 d1 l1 d1 l1 d1 l2 d1 l2 d4 l1 d3 l1 d3 l1 d3 l4 d1 l2 d3 D2'),
]


def plan():
    steps = []
    _,x,y = START
    for shore,inside,route in LEGS:
        for token in route.split():
            key,dx,dy = KEYS[token[0].upper()]
            surf = int(token[0].islower())
            for _ in range(int(token[1:])):
                x,y = x+dx,y+dy
                mode = 'SURF' if surf and not steps[-1][-1] else 'POS'
                steps.append((key,mode,SEA,x,y,surf))
        assert (x,y)==shore
        if inside:
            steps.append(('UP','MAP',FIRST,*inside,0))
            steps.append(('DOWN','MAP',SEA,x,y,0))
    return steps


def city_route():
    city = 'MAP_JOHTO_CIANWOOD_CITY'
    path = [('', 'POS', city,31,46,0)]
    for area,route in [(city,'R3 r2'), (SEA,'r13 d12 r12 d10 R3')]:
        if area == SEA:
            path.append(('RIGHT','MAP',SEA,0,56,1))
            path.append(('DOWN','POS',SEA,0,57,1))
        x,y = path[-1][3:5]
        for leg in route.split():
            key,dx,dy = KEYS[leg[0].upper()]
            surf = int(leg[0].islower())
            for _ in range(int(leg[1:])):
                x,y = x+dx,y+dy
                mode = 'SURF' if surf and not path[-1][-1] else 'POS'
                path.append((key,mode,area,x,y,surf))
    assert path[-1][2:5] == START
    opposite = dict(LEFT='RIGHT',RIGHT='LEFT',UP='DOWN',DOWN='UP')
    back = []
    for current,dest in zip(path[:0:-1],path[-2::-1]):
        mode = 'MAP' if current[2]!=dest[2] else 'SURF' if dest[-1] and not current[-1] else 'POS'
        back.append((opposite[current[0]],mode,*dest[2:]))
    return path[0][2:5],path[1:]+plan()+back


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--city',action='store_true',help='Start and finish at Cianwood Pokemon Center')
    args = parser.parse_args()
    build = args.build.resolve()
    if build==driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('pre' if args.baseline else 'city' if args.city else 'post')
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build,out,[[(SEA,x,y)] for x,y in [(13,38),(48,39),(21,65),(56,77)]],baseline=True)
    else:
        start,steps = city_route() if args.city else (START,plan())
        shots = driver.instrument(build,steps,start)
        run_cases(build,out,1)
        match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
        if not match:
            raise RuntimeError('Emulator did not finish')
        row = bytes.fromhex(match[1])
        done = int.from_bytes(row[:2],'little')
        if row[7] or done != len(steps)+1 or list(row[4:7]) != [*start[1:],0]:
            raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
        for i in range(len(shots)):
            assert (out/f'sea-case1-step{i}.png').stat().st_size
        print('PASS Whirl Islands',len(steps),'inputs',len(shots),'captures')
