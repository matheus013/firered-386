"""Walk from each hideout entrance to its final contact and back in mGBA."""
import argparse
from collections import deque
import json
from pathlib import Path
import struct

import test_dewford_journey as driver
from test_victory_road import run_paths

MAGMA = 'MAP_HOENN_MAGMA_HIDEOUT_'
AQUA = 'MAP_HOENN_AQUA_HIDEOUT_'


def routes():
    data = driver.GAME / 'data'
    layouts = {r['id']: r for r in json.loads((data/'layouts/layouts.json').read_bytes())['layouts'] if 'id' in r}
    maps = {}
    floors = set()
    warps = {}
    for p in (data/'maps').glob('Hoenn_*Hideout_*/map.json'):
        area = json.loads(p.read_bytes())
        name = area['id']
        maps[name] = area
        layout = layouts[area['layout']]
        raw = (driver.GAME/layout['blockdata_filepath']).read_bytes()
        for i, (tile,) in enumerate(struct.iter_unpack('<H', raw)):
            if not tile & 0xC00:
                floors.add((name, i % layout['width'], i // layout['width']))
        for npc in area['object_events']:
            floors.discard((name, npc['x'], npc['y']))
    for name, area in maps.items():
        for warp in area['warp_events']:
            origin = name, warp['x'], warp['y']
            dest = warp['dest_map']
            if dest not in maps:
                floors.discard(origin)
                continue
            arrival = maps[dest]['warp_events'][int(warp['dest_warp_id'])]
            warps[origin] = dest, arrival['x'], arrival['y']

    # South-facing exits fire on the next DOWN press, not when stepping onto them.
    south = {loc for loc in warps if loc[0].startswith(MAGMA)
             and (loc[0], loc[1], loc[2]+1) not in floors}

    def walk(start, goal):
        queue = deque([(start, [])])
        seen = {start}
        while queue:
            (room, x, y), path = queue.popleft()
            if (room, x, y) == goal:
                return [start, *path]
            for key, dx, dy in [('UP',0,-1), ('LEFT',-1,0), ('RIGHT',1,0), ('DOWN',0,1)]:
                step = room, x+dx, y+dy
                if key == 'DOWN' and (room, x, y) in south:
                    dest = warps[room, x, y]
                elif step in floors:
                    dest = step if step in south else warps.get(step, step)
                else:
                    continue
                if dest not in seen:
                    seen.add(dest)
                    queue.append((dest, path+[(key, *dest)]))
        raise ValueError((start, goal, len(seen), {s[0] for s in seen}))

    for start, end in [((MAGMA+'1F',10,23), (MAGMA+'4F',12,22)),
                       ((AQUA+'1F',13,12), (AQUA+'B2F',25,20))]:
        yield walk(start, end)
        yield walk(end, start)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / 'hideout-walk'
    out.mkdir(exist_ok=True)
    paths = list(routes())
    print([len(p)-1 for p in paths])
    run_paths(build, out, paths, checkpoints=True)
