"""Walk from Azalea's Pokemon Center to the far shore of Slowpoke Well and back."""
import argparse
from pathlib import Path
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_AZALEA_TOWN',31,16)
B1, B2 = ('MAP_JOHTO_SLOWPOKE_WELL_B%dF' % n for n in (1,2))
DIR = {'U':('UP',0,-1), 'L':('LEFT',-1,0), 'D':('DOWN',0,1), 'R':('RIGHT',1,0)}


def route():
    steps = [('', 'POS', *START, 0)]

    def walk(sequence, surf=0):
        _, _, area, x, y, _ = steps[-1]
        for leg in sequence.split():
            key, dx, dy = DIR[leg[0]]
            for _ in range(int(leg[1:])):
                x,y = x+dx,y+dy
                mode = 'SURF' if surf and not steps[-1][-1] else 'POS'
                steps.append((key, mode, area, x, y, surf))

    walk('R3 U1 R11 U1 R3 U1 R2 U2 R1 U2 R1 U1')
    steps.append(('UP','MAP',B1,26,29,0))
    walk('U14 L1 U6 R1 U7 L6 D6 L5 U4 L3 U1 L5 D5 L3 D2 L1 D6 R1 D1 R1 D3')
    walk('D5 R6',1)
    walk('U5')
    steps.append(('UP','MAP',B2,16,17,0))
    walk('D1 R1 D2')
    walk('D1 L4 U8',1)
    walk('U4')
    assert steps[-1][2:] == (B2,13,9,0)
    # Retrace the verified route, activating Surf whenever we enter water.
    back = []
    opposite = dict(LEFT='RIGHT',RIGHT='LEFT',UP='DOWN',DOWN='UP')
    for current, destination in zip(steps[:0:-1],steps[-2::-1]):
        mode = 'MAP' if current[2]!=destination[2] else 'SURF' if destination[-1] and not current[-1] else 'POS'
        back.append((opposite[current[0]],mode,*destination[2:]))
    # Ladders deposit the player on the other ladder, not on its approach.
    for i, step in enumerate(back):
        if step[1] == 'MAP':
            area,x,y = step[2:5]
            back[i-1] = (back[i-1][0],'MAP',area,x,y-1,0)
            back[i] = ('DOWN','POS',area,x,y,0)
    return steps[1:]+back


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').is_file() or driver.ACTIVE:
        parser.error('Use a disposable compiled build with DEWFORD_ACTIVE unset')
    out = build/'well'
    out.mkdir(exist_ok=True)
    steps = route()
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Missing mGBA result')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [31,16,0]:
        raise RuntimeError((done, list(row[2:8]), steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Slowpoke Well round trip',len(steps),'commands',len(shots),'captures')


if __name__ == '__main__':
    main()
