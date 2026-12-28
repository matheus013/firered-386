"""Walk from Ecruteak Gym through the Burned Tower floor and back by ladder."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

CITY = 'MAP_JOHTO_ECRUTEAK_CITY'
TOP = 'MAP_JOHTO_BURNED_TOWER_1F'
BASE = 'MAP_JOHTO_BURNED_TOWER_B1F'
START = (CITY,20,49)
KEYS = {'U':('UP',0,-1),'D':('DOWN',0,1),'L':('LEFT',-1,0),'R':('RIGHT',1,0)}


def path():
    steps = [START]

    def walk(route):
        area,x,y = steps[-1][-3:]
        for leg in route.split():
            key,dx,dy = KEYS[leg[0]]
            for _ in range(int(leg[1:])):
                x,y = x+dx,y+dy
                steps.append((key,area,x,y))

    walk('R3 U1 R1 U22 L1 U8 L1 U3')
    steps.append(('UP',TOP,15,22))
    walk('U3 L5 U1 L5 U1 L1 U5 R11')
    steps.append(('RIGHT',BASE,16,12))
    walk('R6 U2 R4 U2')
    steps.append(('UP',TOP,24,10))
    walk('L1 D2 L6 U1 L2 D1 L11 D5 R1 D1 R5 D1 R5 D3')
    steps.append(('DOWN',CITY,22,15))
    walk('D3 R1 D8 R1 D22 L1 D1 L3')
    assert steps[-1][1:] == START
    return steps


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'burned'
    out.mkdir(exist_ok=True)
    route = path()
    run_paths(build,out,[route])
    print(len(route)-1,'commands')
