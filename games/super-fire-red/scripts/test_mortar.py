"""Walk a full Route 42 Mt. Mortar loop through the basement and 2F and the falls."""
from pathlib import Path
import argparse
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_ROUTE42',40,12)
SOUTH, NORTH, LOWER, UPPER = ['MAP_JOHTO_MT_MORTAR_'+k for k in ('1F_SOUTH','1F_NORTH','B1F','2F')]
DIR = {'U':'UP','D':'DOWN','L':'LEFT','R':'RIGHT'}


def plan():
    steps = [('UP','MAP',SOUTH,30,50,0)]

    def walk(commands):
        _,_,room,x,y,_ = steps[-1]
        # Lowercase legs are on water. Uppercase legs are on foot.
        for leg in commands.split():
            key = leg[0].upper()
            surf = int(leg[0].islower())
            for _ in range(int(leg[1:])):
                x += (key=='R')-(key=='L')
                y += (key=='D')-(key=='U')
                mode = 'SURF' if surf and not steps[-1][-1] else 'POS'
                steps.append((DIR[key],mode,room,x,y,surf))

    walk('U3')
    steps.append(('UP','MAP',LOWER,19,29,0))
    walk('R5 D3 R3 r1 u16 r4 U2 R1 r1 u5 l12 d1 l8 L5 U1 L1 U1 L1 U3 L1 U2 L2')
    steps.append(('LEFT','MAP',NORTH,3,19,0))
    walk('U15 R1 U1 R1 U1 R4 D1 R9 D1 R1 D2 R4 U2 R2 D4 L6 D4 L10 U2')
    steps.append(('UP','MAP',UPPER,3,9,0))
    walk('R2 D1 R5 U3 R1 U1 R9 D1 R12 D5 L4 D1 d1 l4 d3 D1 L10 D2 L4 l1 d5 D1 R6 D1 R9 U4 R1 U1 R6 r1 d3 D2 L1 D1 L1 D5 d3 l2 L1 D1 L4 U1 L6 D1')
    steps.append(('DOWN','MAP',SOUTH,30,24,0))
    walk('L1 l3 d6 r4 d5')
    steps.append(('DOWN','MAP',SOUTH,30,40,1))
    walk('d4 l4 d5 r2 R2 D1')
    steps.append(('DOWN','MAP',*START,0))
    return steps


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'mortar'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [40,12,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Mt Mortar',len(steps),'commands',len(shots),'captures')
