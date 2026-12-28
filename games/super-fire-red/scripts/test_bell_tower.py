"""Travel by D-pad from Ecruteak through the sage's annex to the tower roof and back."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = 'MAP_JOHTO_ECRUTEAK_CITY'
OFFICE = CITY+'_SAGE_OFFICE_1'
ANNEX = CITY+'_SAGE_OFFICE_2'
TRAIL = 'MAP_JOHTO_BELLCHIME_TRAIL'
FLOORS = [TRAIL]+[f'MAP_JOHTO_TIN_TOWER_{i}F' for i in range(1,10)]+['MAP_JOHTO_TIN_TOWER_ROOF_DAY']
START = (CITY,39,23)
KEYS = {'U':('UP',0,-1),'D':('DOWN',0,1),'L':('LEFT',-1,0),'R':('RIGHT',1,0)}

# A digit marks a two-tile ledge jump. The return route uses different ledges.
UP = [
    ('RUURRRUUUUUUUUUUULLLL',2,9,4),
    ('RRDDDDDDDDLLDDDD',3,10,16),
    ('RUURR2RRUUUULL2L2DLLLLUL2L2UUUURR2R2R2R2R2RRUU',4,15,4),
    ('LDDL2L2D2LLLLL2L2UU',5,2,6),
    ('UUUURRR2RR2D2LL2L2D2D2D2D2D2R2R2D2RD',6,10,16),
    ('UUUUURURRRRUUUUUUULLLLLLLLLLLLLLDDDD2D2RD',7,2,11),
    ('UUUUUURRRRURRRR2R2RDDD2D2D2D2LLLLLDDD',9,1,7),
    ('DDDDDD',8,11,5), ('LLLLLLLLDLLD',9,15,9),
    ('UUUULLLLLL',8,11,9), ('LDDLLLL',10,10,14),
]
DOWN = [
    ('DDDDD',8,6,11), ('RRRRUUR',9,9,5), ('RRRRRRDDDD',8,1,7),
    ('RURRURRRRRRR',9,1,13), ('UUUUUU',7,9,17),
    ('UUULL2L2L2UUU',6,2,11), ('LDDDR2R2R2R2RDD',5,9,17),
    ('ULL2L2L2D',4,2,17), ('UUUUUR2R2UUUUL2L2UU',5,2,6),
    ('UD',4,2,6), ('URRURRRR2R2RRRR',3,16,4),
    ('LLLL2L2L2L2L2LDDDDDDDDD2RRRRR2RRDD',2,9,16),
    ('RRUUUUUUUUUUUULL',1,9,4),
]


def plan():
    steps = []

    def walk(keys):
        area,x,y = steps[-1][2:5]
        for button,jump in re.findall(r'([UDLR])(2?)',keys):
            key,dx,dy = KEYS[button]
            x += dx * (2 if jump else 1)
            y += dy * (2 if jump else 1)
            steps.append((key,'POS',area,x,y,0))

    def warp(button,area,x,y):
        steps.append((KEYS[button][0],'MAP',area,x,y,0))

    warp('U',OFFICE,4,7)
    walk('LLLUUUUU')
    warp('U',ANNEX,4,7)
    walk('LUUUUURRRR')
    warp('U',TRAIL,8,37)
    walk('R'*24+'DDDDDDRRRU')
    warp('U',FLOORS[1],9,17)
    for keys,level,x,y in UP:
        walk(keys[:-1])
        warp(keys[-1],FLOORS[level],x,y)
    walk('UUUUU')
    for keys,level,x,y in DOWN:
        walk(keys[:-1])
        warp(keys[-1],FLOORS[level],x,y)
    walk('RRRRDDDDDDDDDLLLLDDDD')
    warp('D',TRAIL,35,42)
    walk('DLLLUUUUUU'+'L'*24)
    warp('L',ANNEX,7,2)
    walk('LLLLDDDDDR')
    warp('D',OFFICE,1,2)
    walk('DDDDDRRR')
    warp('D',*START)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'bell-post'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [39,23,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Bell Tower',len(steps),'inputs',len(shots),'captures')


if __name__ == '__main__':
    main()
