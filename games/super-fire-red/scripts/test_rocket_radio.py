"""Explore both 5F studios and follow all six basement stair pairs from the Mart."""
import argparse
from pathlib import Path
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases
from test_whirl import KEYS

SHOP = 'MAP_JOHTO_MAHOGANY_TOWN_MART'
BASE = 'MAP_JOHTO_ROCKET_HIDEOUT_B'
RADIO = 'MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_'
ROUTES = {
    'hideout': (('MAP_JOHTO_MAHOGANY_TOWN',15,11), [
        ('U',SHOP,4,7,'U2'),
        ('L',BASE+'1F',47,2,'L1 D1 L24 D17'),
        ('L',BASE+'2F',2,21,'D1 R1 D1 R2 D2 R5 U2 R6 D3 R13 U6'),
        ('L',BASE+'3F',28,18,'D1 R1 D1 R5 U15 L3 U3'),
        ('R',BASE+'2F',29,6,'U1 L1 U1 L2 U1 L22 D1'),
        ('L',BASE+'3F',2,2,'D6'),
        ('R',BASE+'2F',4,11,'R1'),
    ]),
    'radio': (('MAP_JOHTO_GOLDENROD_CITY',16,23), [
        ('U',RADIO+'1F',6,8,'R4 U5 L1 U1'),
        ('R',RADIO+'2F',3,2,'R6'),
        ('R',RADIO+'3F',3,2,'R6'),
        ('R',RADIO+'4F',10,5,'R1 D1 R7 U1'),
        ('R',RADIO+'5F',12,5,'D1 L1 D1 L1 D1'),
    ]),
    'radio_east': (('MAP_JOHTO_GOLDENROD_CITY',16,23), [
        ('U',RADIO+'1F',6,8,'R4 U5 L1 U1'),
        ('R',RADIO+'2F',3,2,'R6'),
        ('R',RADIO+'3F',3,2,'R5 D4 R1'),
        ('R',RADIO+'4F',28,5,''),
        ('R',RADIO+'5F',25,5,'R3 D4'),
    ]),
}


def plan(start, legs):
    steps = []
    for move,room,x,y,route in legs:
        steps.append((move,'MAP',room,x,y))
        for token in route.split():
            key = token[0]
            _,dx,dy = KEYS[key]
            for _ in range(int(token[1:])):
                x,y = x+dx,y+dy
                steps.append((key,'POS',room,x,y))
    back = []
    previous = start
    for key,mode,room,x,y in steps:
        back.append((dict(U='D',D='U',L='R',R='L')[key],mode,*previous))
        previous = room,x,y
    return [(KEYS[k][0],mode,*dest,0) for k,mode,*dest in steps+back[::-1]]


def test_route(build,which):
    out = build/which
    out.mkdir(exist_ok=True)
    start, legs = ROUTES[which]
    steps = plan(start,legs)
    shots = driver.instrument(build,steps,start)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or tuple(row[4:7]) != (*start[1:],0):
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS',which,len(steps),'inputs',len(shots),'captures')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--only',choices=ROUTES)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    for name in ([args.only] if args.only else ROUTES):
        test_route(build,name)
