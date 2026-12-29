"""Walk from Route 28 to the summit of Mt. Silver and back."""
from pathlib import Path
import argparse
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_ROUTE28',1,10)
OUT, LOWER, MIDDLE, UPPER, TOP = ('MAP_JOHTO_MT_SILVER_'+k for k in ('OUTSIDE','1F','2F','3F','SUMMIT'))
SIDE = 'MAP_JOHTO_MT_SILVER_MOUNTAIN_SIDE'
SNOW = 'MAP_JOHTO_MT_SILVER_SNOW'
DIR = {'U':'UP','D':'DOWN','L':'LEFT','R':'RIGHT'}


def plan():
    steps = [('LEFT','POS',START[0],0,10,0), ('LEFT','MAP',OUT,43,16,0)]

    def walk(commands):
        _,_,room,x,y,_ = steps[-1]
        for leg in commands.split():
            key = leg[0]
            for _ in range(int(leg[1:])):
                x += (key=='R')-(key=='L')
                y += (key=='D')-(key=='U')
                steps.append((DIR[key],'POS',room,x,y,0))

    walk('L4 U3 L10 D3 L3 D3 L9 U11')
    steps.append(('UP','MAP',LOWER,43,46,0))
    walk('U4 L2 U4 R3 U6')
    steps.append(('UP','MAP',MIDDLE,25,36,0))
    walk('U21 L10 U4 L4 U4 L5 U5 R19')
    steps.append(('UP','MAP',SIDE,10,20,0))
    walk('U5 R5 U8 L5 U5')
    steps.append(('UP','MAP',UPPER,32,15,0))
    walk('U1 L20 U12')
    steps.append(('UP','MAP',SNOW,10,20,0))
    walk('U5 L5 U8 R5 U5')
    steps.append(('UP','MAP',TOP,10,21,0))
    walk('U17')
    steps[-1] = ('UP','MAP',TOP,10,4,0)
    walk('D17')
    steps.append(('DOWN','MAP',SNOW,10,2,0))
    walk('D5 L5 D8 R5 D5')
    steps.append(('DOWN','MAP',UPPER,12,2,0))
    walk('D12 R20 D1')
    steps.append(('DOWN','MAP',SIDE,10,2,0))
    walk('D5 R5 D8 L5 D5')
    steps.append(('DOWN','MAP',MIDDLE,25,2,0))
    walk('L19 D5 R5 D4 R4 D4 R10 D21')
    steps.append(('DOWN','MAP',LOWER,44,32,0))
    walk('D6 L3 D4 R2 D4')
    steps.append(('DOWN','MAP',OUT,17,8,0))
    walk('D11 R9 U3 R3 U3 R10 D3 R4')
    steps.append(('RIGHT','MAP',START[0],0,10,0))
    walk('R1')
    return steps


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'silverpost'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [1,10,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Mt Silver',len(steps),'commands',len(shots),'captures')
