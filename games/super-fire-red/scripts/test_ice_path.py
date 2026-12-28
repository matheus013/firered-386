"""Walk Route 44 to Blackthorn via all five Ice Path maps, then return."""
from pathlib import Path
import argparse
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases
from test_victory_road import run_paths

START = ('MAP_JOHTO_ROUTE44',68,13)
END = ('MAP_JOHTO_BLACKTHORN_CITY',42,23)
F,B1,B2,B3,B4 = ['MAP_JOHTO_ICE_PATH_'+key for key in ('1F','B1F','B2F','B3F','B4F')]
KEYS = {'U':('UP',0,-1),'D':('DOWN',0,1),'L':('LEFT',-1,0),'R':('RIGHT',1,0)}

# A digit following an input counts the total distance including automatic sliding.
OUTWARD = [
    (F,14,24,'UURRRRRRRRRR2D4R4D2RURRRRRUUUURRUURRUUUULLDDLLLLLULLLDLLLLU2L6U10LD9LU8L5D2R9D3R5RRRUUUURRRRRRRRRRRRRRDDRRRURRRR'),
    (B1,9,20,'DLLDL'),
    (B2,7,21,'RUUU6R7DDR'),
    (B4,9,18,'RUURURURRRRRRDRRDDDR'),
    (B3,14,8,'UURRRRRRRDDD5LLU2ULLDLLLDD7LDDR'),
    (B1,17,34,'URRRRRRDD2R3DDL7UL2LLLLULULUUUL'),
    (F,50,18,'DLLLDDL2D3R4D5DDD'),
]
RETURN = [
    (F,49,32,'UUUU8L4D3L3D4R8U3L4U5UURRRR'),
    (B1,10,32,'DRDDDDRRRRRRR5U2RUULLLLLDL'),
    (B3,14,21,'LUUU6L4U3URURRRR'),
    (B4,21,18,'LUUULULLLLLLDDLDDLLL'),
    (B2,16,15,'LL8D4RDDL'),
    (B1,6,22,'URURR'),
    (F,50,10,'DLLLLLLLUULLLLLLLLLLLLLDDLDDLLLL14D5R13DRRRURRRDRRRRRRUURRDDDDDDLDDLLLDDLLLLLL2U2L4U4LDLLLLLLLLDDL'),
]


def trip(route,destination):
    steps = [('UP','MAP',*route[0][:3],0)]
    for i,(area,x,y,legs) in enumerate(route):
        for key,distance in re.findall(r'([UDLR])(\d*)',legs):
            button,dx,dy = KEYS[key]
            x += dx*int(distance or 1)
            y += dy*int(distance or 1)
            steps.append((button,'POS',area,x,y,0))
        if i+1 < len(route):
            steps[-1] = (button,'MAP',*route[i+1][:3],0)
    steps.append(('DOWN','MAP',*destination,0))
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('ice-pre' if args.baseline else 'ice-post')
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build,out,[[(F,49,y),('RIGHT',F,50,y)] for y in (10,18)])
        return
    steps = trip(OUTWARD,END)+trip(RETURN,START)
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [68,13,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Ice Path round trip',len(steps),'commands',len(shots),'captures')


if __name__ == '__main__':
    main()
