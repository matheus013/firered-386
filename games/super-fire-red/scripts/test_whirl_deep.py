"""Cross all seven Whirl Islands maps from the southeast beach and return."""
import argparse
from pathlib import Path
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases
from test_whirl import KEYS, SEA

MAPS = [SEA]+['MAP_JOHTO_WHIRL_ISLANDS_'+name for name in
              ('1F','B1F','B1F_INNER','B2F','B3F','DESCENT','LUGIA_CHAMBER')]
START = (SEA,56,77)
# Each segment starts at a natural ladder/door transition. Lowercase is Surf.
LEGS = [
    ('U',1,51,54,'L2 U2 L3 U1 L1 U10'),
    ('U',2,72,51,'D4 R3 U3 R1 U6 L1 U6 R1 U4 L1 U2 L6 D1 L1 D3 L1 D2 R1 D17 R1 D4 L1 D1 L3 U12 L1 U2 L1 U2 L1 U1 L2 U1 L1 U2 L16 U5'),
    ('U',3,8,24,'U4 R12'),
    ('R',4,60,17,'L10 U1 L40'),
    ('L',5,9,17,'R6 U1 R13 r1 u1 r12 D1 R11 r3 D1 R4'),
    ('R',6,57,93,'L2 l6 u3 l1 u1 l13 U3'),
    ('U',7,29,35,'U2 D2'),
    ('D',6,35,86,'R5 r7 R4 r5 d3 r1 d1 D2'),
    ('D',5,60,17,'L8 U1 L11 l4 u1 l12 L8 l7 L1 D1'),
    ('D',4,9,16,'R51'),
    ('D',3,21,20,'L13 D4'),
    ('D',2,43,37,'R1 D4 R8 D1 R10 D2 R1 D2 R1 D3 R1 D12 R1 D1 R3 U5 L1 U17 L1 U2 R1 U3 R1 U1 R7 D5 L1 D4 R1 D9 L1 D3 L3 U3'),
    ('U',1,45,40,'D7 R2 D4 R4 D3'),
    ('D',0,56,77,''),
]


def plan():
    steps = []
    for move,index,x,y,route in LEGS:
        room = MAPS[index]
        steps.append((KEYS[move][0],'MAP',room,x,y,0))
        for token in route.split():
            key,dx,dy = KEYS[token[0].upper()]
            surf = int(token[0].islower())
            for _ in range(int(token[1:])):
                x,y = x+dx,y+dy
                mode = 'SURF' if surf and not steps[-1][-1] else 'POS'
                steps.append((key,mode,room,x,y,surf))
    return steps


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build==driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'deep'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [56,77,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Whirl Islands deep',len(steps),'inputs',len(shots),'captures')
