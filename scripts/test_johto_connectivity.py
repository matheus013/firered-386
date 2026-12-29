"""Static Johto walking audit. No Surf, story flags or simulated NPC movement."""
from collections import deque
import json
from pathlib import Path
import re
import struct
import unittest


GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
MAPS = {m['id']: m for m in (json.loads(p.read_text()) for p in GAME.glob('data/maps/Johto_*/map.json'))}
LAYOUTS = {l['id']: l for l in json.loads((GAME / 'data/layouts/layouts.json').read_text())['layouts']
           if 'id' in l}
OPPOSITE = {'left': 'right', 'right': 'left', 'up': 'down', 'down': 'up'}
ROAD = ['MAP_JOHTO_' + name for name in (
    'NEW_BARK_TOWN', 'ROUTE29', 'CHERRYGROVE_CITY', 'ROUTE30', 'ROUTE31',
    'GATE_ROUTE31_VIOLET_CITY', 'VIOLET_CITY')]


def attributes(prefix='gTileset_JohtoPilot'):
    folder = GAME / 'src/data/tilesets'
    files = dict(re.findall(r'const u32 (\w+)\[\] = INCBIN_U32\("([^"]+)"',
                            (folder / 'metatiles.h').read_text()))
    for name, body in re.findall(r'const struct Tileset (gTileset_\w+) =\s*\{(.*?)\};',
                                 (folder / 'headers.h').read_text(), re.S):
        if not name.startswith(prefix):
            continue
        symbol = re.search(r'\.metatileAttributes = (\w+)', body)[1]
        yield name, [v & 0x1ff for v, in struct.iter_unpack('<I', (GAME / files[symbol]).read_bytes())]


def footpaths():
    tiles = dict(attributes())
    cells = {}
    for name in ROAD:
        header = MAPS[name]
        layout = LAYOUTS[header['layout']]
        primary, secondary = tiles[layout['primary_tileset']], tiles[layout['secondary_tileset']]
        occupied = {(o['x'], o['y']) for o in header['object_events']}
        blocks = (GAME / layout['blockdata_filepath']).read_bytes()
        for i, (block,) in enumerate(struct.iter_unpack('<H', blocks)):
            y, x = divmod(i, layout['width'])
            if block & 0xc00 or block >> 12 not in (0, 3) or (x, y) in occupied:
                continue
            tile = block & 0x3ff
            behavior = primary[tile] if tile < 640 else secondary[tile - 640]
            # Ground, grass, shallow water, sand, rock stairs, east/west arrows.
            if behavior in (0, 2, 0x17, 0x21, 0x2a, 0x62, 0x63):
                cells[name, x, y] = behavior
    return cells


def adjacent(cell, cells):
    name, x, y = cell
    header = MAPS[name]
    layout = LAYOUTS[header['layout']]
    for dx, dy, direction in ((1, 0, 'right'), (-1, 0, 'left'), (0, 1, 'down'), (0, -1, 'up')):
        a, b = x + dx, y + dy
        if 0 <= a < layout['width'] and 0 <= b < layout['height']:
            yield name, a, b
            continue
        for edge in header['connections'] or []:
            target = edge['map']
            if edge['direction'] != direction or target not in ROAD:
                continue
            dest = LAYOUTS[MAPS[target]['layout']]
            if dx:
                yield target, 0 if dx > 0 else dest['width'] - 1, y - edge['offset']
            else:
                yield target, x - edge['offset'], 0 if dy > 0 else dest['height'] - 1
    # Route 31 and Violet have adjacent layouts, but access is via the gate.
    for warp in header['warp_events']:
        target = warp['dest_map']
        if (warp['x'], warp['y']) != (x, y) or target not in ROAD:
            continue
        arrival = MAPS[target]['warp_events'][int(warp['dest_warp_id'])]
        other = target, arrival['x'], arrival['y']
        arrow = 0x63 if ROAD.index(target) > ROAD.index(name) else 0x62
        if cells[cell] == arrow and cells.get(other) == (arrow ^ 1):
            yield other


def distance(cells, start, goal):
    if start not in cells or goal not in cells:
        return None
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        cell, steps = queue.popleft()
        if cell == goal:
            return steps
        for dest in adjacent(cell, cells):
            if dest in cells and dest not in seen:
                seen.add(dest)
                queue.append((dest, steps + 1))
    return None


class JohtoConnectivity(unittest.TestCase):
    def test_all_johto_seams_have_matching_reverse_offset(self):
        for name, header in MAPS.items():
            for edge in header['connections'] or []:
                with self.subTest(origin=name, target=edge['map']):
                    reverse = MAPS[edge['map']]['connections'] or []
                    self.assertTrue(any(r['map'] == name and r['direction'] == OPPOSITE[edge['direction']]
                                        and r['offset'] == -edge['offset'] for r in reverse))

    def test_home_to_both_centers_and_back(self):
        cells = footpaths()
        stops = []
        for name, suffix in ((ROAD[0], '_PLAYERS_HOUSE_1F'), (ROAD[2], '_POKEMON_CENTER_1F'),
                             (ROAD[-1], '_POKEMON_CENTER_1F')):
            door, = [w for w in MAPS[name]['warp_events'] if w['dest_map'] == name + suffix]
            stops.append((name, door['x'], door['y'] + 1))
        for start, goal in zip(stops, stops[1:]):
            for a, b in ((start, goal), (goal, start)):
                with self.subTest(origin=a, destination=b):
                    self.assertIsNotNone(distance(cells, a, b))
        without_gate = {cell: value for cell, value in cells.items() if cell[0] != ROAD[5]}
        self.assertIsNone(distance(without_gate, stops[1], stops[2]), 'Unexpected bypass of Route 31 gate')


if __name__ == '__main__':
    unittest.main()
