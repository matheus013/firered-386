"""Walk Route 106 to Steven's room through both basements and return through the same stairs."""
from pathlib import Path
from collections import deque
import json
import re
import struct
import argparse

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_HOENN_ROUTE106', 48, 17)
DIRECTIONS = [('UP',0,-1),('LEFT',-1,0),('RIGHT',1,0),('DOWN',0,1)]


def plan():
    data = driver.GAME/'data'
    layouts = json.loads((data/'layouts/layouts.json').read_text())['layouts']
    rooms = {}
    for key in ('1F','B1F','B2F','StevensRoom'):
        folder = data/'maps'/('Hoenn_GraniteCave_'+key)
        area = json.loads((folder/'map.json').read_text())
        layout = next(l for l in layouts if l.get('id') == area['layout'])
        blocks = [i for i, in struct.iter_unpack('<H',(driver.GAME/layout['blockdata_filepath']).read_bytes())]
        rooms[area['id']] = (area['warp_events'], layout['width'], blocks)
    current = 'MAP_HOENN_GRANITE_CAVE_1F'
    point = (37,12)
    steps = [('UP','MAP',current,*point,0)]
    for slot in (2,3,0,0,3,0,1,2,1,1,0):
        doors, width, blocks = rooms[current]
        exit = doors[slot]
        walls = {(e['x'],e['y']) for e in doors}
        target = (exit['x'],exit['y'])
        arrow = current.endswith('_1F') and slot in (0,3)
        if arrow:
            target = (target[0],target[1]-1)
        queue = deque([(point,[])])
        seen = {point}
        while queue:
            (x,y), path = queue.popleft()
            if (x,y) == target:
                break
            for key,dx,dy in DIRECTIONS:
                pos = x+dx,y+dy
                if pos in seen or (pos in walls and pos != target):
                    continue
                if not (0 <= pos[0] < width and 0 <= pos[1] < len(blocks)//width):
                    continue
                if blocks[pos[1]*width+pos[0]] & 0xc00 and pos != target:
                    continue
                queue.append((pos,path+[(key,'POS',current,*pos,0)]))
                seen.add(pos)
        else:
            raise RuntimeError((current,slot))
        if arrow:
            path.append(('DOWN','POS',current,exit['x'],exit['y'],0))
            path.append(('DOWN',))
        current = exit['dest_map']
        if current in rooms:
            arrival = rooms[current][0][int(exit['dest_warp_id'])]
            point = (arrival['x'],arrival['y'] + int(current.endswith('_ROOM')))
        else:
            point = START[1:]
        path[-1] = (path[-1][0],'MAP',current,*point,0)
        steps.extend(path)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    steps = plan()
    out = build/'granite'
    out.mkdir(exist_ok=True)
    shots = driver.instrument(build,steps,START)
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [48,17,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Granite Cave loop',len(steps),'inputs',len(shots),'captures')


if __name__ == '__main__':
    main()
