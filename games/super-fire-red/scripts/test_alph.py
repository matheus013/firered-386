"""Walk through both Alph gates, the lab, lower hall and both Union Cave exits."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths

R32, R36, UNION, ALPH, WEST, NORTH, LAB, HALL = [
    'MAP_JOHTO_'+k for k in ('ROUTE32','ROUTE36','UNION_CAVE_B1F','RUINS_OF_ALPH_OUTSIDE',
                             'GATE_RUINS_OF_ALPH_ROUTE32','GATE_RUINS_OF_ALPH_ROUTE36',
                             'RUINS_OF_ALPH_LAB','RUINS_OF_ALPH_B1F')]
KEYS = {'U':('UP',0,-1), 'D':('DOWN',0,1), 'R':('RIGHT',1,0), 'L':('LEFT',-1,0)}


def walk(steps,sequence):
    room,x,y = steps[-1][-3:]
    for part in sequence.split():
        key,dx,dy = KEYS[part[0]]
        for _ in range(int(part[1:])):
            x,y = x+dx,y+dy
            steps.append((key,room,x,y))


def cases(baseline):
    starts = [(R32,14,3),(R36,56,24),(UNION,3,12),(UNION,3,2)]
    if baseline:
        return [[start] for start in starts]
    east = [starts[0],('LEFT',R32,13,3),('LEFT',WEST,11,5)]
    walk(east,'L10')
    east.append(('LEFT',ALPH,38,27))
    walk(east,'U2 L8 U1 L1 U7 R7')
    east.append(('UP',LAB,2,7))
    walk(east,'U2 D2')
    east.append(('DOWN',ALPH,36,17))
    walk(east,'D2 L3 D2 L4 D1 L8')
    east.append(('UP',HALL,15,16))
    walk(east,'D1')
    east.append(('UP',ALPH,21,22))
    walk(east,'R3 U1 R1 U2 R1 U8 L4 U2 L1 U2 L1')
    east.append(('UP',NORTH,7,9))
    walk(east,'U7')
    east.append(('UP',R36,56,25))
    walk(east,'U1')
    north = [starts[1],('DOWN',R36,56,25),('DOWN',NORTH,7,2)]
    walk(north,'D7')
    north.append(('DOWN',ALPH,20,7))
    walk(north,'D8 R5 D2 R1 D9 R1 D1 R11')
    north.append(('RIGHT',WEST,1,5))
    walk(north,'R10')
    north.append(('RIGHT',R32,13,3))
    walk(north,'R1')
    paths = [east,north]
    for start,(x,y) in zip(starts[2:],[(14,37),(13,26)]):
        trip = [start,('DOWN',UNION,3,start[2]+1),('DOWN',ALPH,x,y)]
        walk(trip,'L2 R2')
        trip.extend([('UP',UNION,3,start[2]+1),('UP',*start)])
        paths.append(trip)
    return paths


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build==driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build with DEWFORD_ACTIVE unset')
    out = build/('alph-pre' if args.baseline else 'alph-post')
    out.mkdir(exist_ok=True)
    run_paths(build,out,cases(args.baseline))

