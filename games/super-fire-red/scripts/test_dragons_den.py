"""Walk from Blackthorn Gym to the shrine and back with four Surf launches."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = 'MAP_JOHTO_BLACKTHORN_CITY'
ENTRY, LAKE, SHRINE = ('MAP_JOHTO_DRAGONS_DEN_'+k for k in ('ENTRANCE','CAVERN','SHRINE'))
START = (CITY,24,27)
KEYS = {'U':('UP',0,-1),'D':('DOWN',0,1),'L':('LEFT',-1,0),'R':('RIGHT',1,0)}


def plan():
    steps = []

    def walk(area,x,y,route,surf=0):
        for leg in route.split():
            key,dx,dy = KEYS[leg[0]]
            for _ in range(int(leg[1:])):
                x,y = x+dx,y+dy
                steps.append((key,'POS',area,x,y,surf))

    walk(*START,'R5 U1')
    steps.append(('UP','SURF',CITY,29,25,1))
    walk(CITY,29,25,'U8 L3',1)
    walk(CITY,26,17,'U4')
    steps.append(('UP','MAP',ENTRY,4,5,0))
    walk(ENTRY,4,5,'U2')
    steps.append(('RIGHT','MAP',ENTRY,4,13,0))
    walk(ENTRY,4,13,'D1 R1 D1')
    steps.append(('DOWN','MAP',LAKE,31,4,0))
    walk(LAKE,31,4,'D15')
    steps.append(('DOWN','SURF',LAKE,31,20,1))
    water = 'D5 L5 D2 L3 D2 L1 D1 L4 D1 L3 D17 R16'
    walk(LAKE,31,20,water,1)
    steps.append(('UP','POS',LAKE,31,47,0))
    steps.append(('UP','MAP',SHRINE,6,16,0))
    walk(SHRINE,6,16,'U7 D7')
    steps.append(('DOWN','MAP',LAKE,31,47,0))
    steps.append(('DOWN','SURF',LAKE,31,48,1))
    walk(LAKE,31,48,' '.join(w.translate(str.maketrans('UDLR','DURL'))
                             for w in reversed(water.split())),1)
    walk(LAKE,31,20,'U16')
    steps.append(('UP','MAP',ENTRY,5,15,0))
    walk(ENTRY,5,15,'U2')
    steps.append(('LEFT','MAP',ENTRY,5,3,0))
    walk(ENTRY,5,3,'L1 D2')
    steps.append(('DOWN','MAP',CITY,26,13,0))
    walk(CITY,26,13,'D3')
    steps.append(('DOWN','SURF',CITY,26,17,1))
    walk(CITY,26,17,'R3 D8',1)
    walk(CITY,29,25,'D2 L5')
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'den'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [24,27,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Dragons Den',len(steps),'inputs',len(shots),'captures')


if __name__ == '__main__':
    main()
