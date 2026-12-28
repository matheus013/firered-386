"""Verify reversible, cell-by-cell Surf access from Route 104 to Dewford.

This is a geometry test. It does not run movement scripts or simulate battles.
"""
from pathlib import Path
import json
import re
import struct
import sys
import unittest

GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
sys.path.insert(0, str(GAME / 'scripts'))
try:
    from dewford_path import _walk
    from region_water_cases import coastal_grid
finally:
    sys.path.pop(0)


def build_grids():
    layouts = {row['id']: row for row in json.loads(
        (GAME / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in row}
    folder = GAME / 'src/data/tilesets'
    attrs = dict(re.findall(r'const u32 (\w+)\[\] = INCBIN_U32\("([^"]+)"',
                            (folder / 'metatiles.h').read_text()))
    tables = {}
    for name, body in re.findall(r'const struct Tileset (gTileset_HoennPilot\w+) =\s*\{(.*?)\};',
                                 (folder / 'headers.h').read_text(), re.S):
        symbol = re.search(r'\.metatileAttributes = (\w+)', body)[1]
        tables[name] = [v for v, in struct.iter_unpack('<I', (GAME / attrs[symbol]).read_bytes())]
    grids = {}
    for name in ('Route104', 'Route105', 'Route106', 'DewfordTown'):
        grid = coastal_grid(GAME, layouts, tables, 'Hoenn_' + name)
        header, width, _, water, land = grid
        blocks = (GAME / layouts[header['layout']]['blockdata_filepath']).read_bytes()
        for i, (block,) in enumerate(struct.iter_unpack('<H', blocks)):
            pos = i % width, i // width
            if block >> 12 not in (0, 1):
                water.discard(pos)
            if block >> 12 not in (0, 3):
                land.discard(pos)
        for warp in header['warp_events']:
            water.discard((warp['x'], warp['y']))
            land.discard((warp['x'], warp['y']))
        for obj in header['object_events']:
            if obj['movement_type'].startswith(('MOVEMENT_TYPE_WANDER', 'MOVEMENT_TYPE_WALK_')):
                rx, ry = obj['movement_range_x'], obj['movement_range_y']
                for x in range(obj['x'] - rx, obj['x'] + rx + 1):
                    for y in range(obj['y'] - ry, obj['y'] + ry + 1):
                        water.discard((x, y))
                        land.discard((x, y))
        grids[name] = grid
    return grids


# Consecutive sections on the same map mark the only two shore transitions.
SECTIONS = (
    ('Route104', False, (39, 62), (20, 74)),
    ('Route104', True, (20, 75), (20, 79)),
    ('Route105', True, (20, 0), (20, 79)),
    ('Route106', True, (20, 0), (71, 19)),
    ('DewfordTown', True, (11, 0), (11, 8)),
    ('DewfordTown', False, (11, 9), (2, 11)),
)


def journey(grids, north=False):
    """Return the actual cells, starting on foot and using Surf once."""
    path = []
    sections = reversed(SECTIONS) if north else SECTIONS
    for name, surfing, start, end in sections:
        if north:
            start, end = end, start
        header, _, height, water, land = grids[name]
        if path:
            previous, was_surfing, (x, y) = path[-1]
            if previous == name:
                if surfing == was_surfing or start != (x, y + (-1 if north else 1)):
                    raise ValueError(f'Invalid shore transition at {name} {start}')
            else:
                source, _, source_height, _, _ = grids[previous]
                direction = 'up' if north else 'down'
                offsets = [c['offset'] for c in source['connections'] or []
                           if c['direction'] == direction and c['map'] == header['id']]
                if (not (surfing and was_surfing) or len(offsets) != 1
                        or y != (0 if north else source_height - 1)
                        or start != (x - offsets[0], height - 1 if north else 0)):
                    raise ValueError(f'Invalid crossing from {previous} to {name}')
        path.append((name, surfing, start))
        try:
            for _, pos in _walk(water if surfing else land, start, end):
                path.append((name, surfing, pos))
        except ValueError as exc:
            raise ValueError(f'{name}: {exc}') from exc
    return path


class WestCoastTests(unittest.TestCase):
    def test_both_directions(self):
        grids = build_grids()
        for north in (False, True):
            path = journey(grids, north)
            self.assertEqual((path[0][1], path[-1][1]), (False, False))
            self.assertEqual(sum(a[1] != b[1] for a, b in zip(path, path[1:])), 2)
            for (name, _, (x, y)), (dest, _, (u, v)) in zip(path, path[1:]):
                if name == dest:
                    self.assertEqual(abs(x - u) + abs(y - v), 1, (name, x, y))
            print(f'{path[0][0]} to {path[-1][0]}: {len(path)-1} moves')

    def test_blocked_dewford_landing(self):
        grids = build_grids()
        grids['DewfordTown'][4].remove((11, 9))
        for north in (False, True):
            with self.assertRaisesRegex(ValueError, 'DewfordTown'):
                journey(grids, north)

    def test_disconnected_sea_despite_open_boundaries(self):
        grids = build_grids()
        water = grids['Route105'][3]
        water.difference_update({pos for pos in water if pos[1] == 40})
        for north in (False, True):
            with self.assertRaisesRegex(ValueError, 'Route105'):
                journey(grids, north)

    def test_return_connection_offset(self):
        grids = build_grids()
        for edge in grids['DewfordTown'][0]['connections']:
            if edge['direction'] == 'up':
                edge['offset'] += 1
        journey(grids)
        with self.assertRaisesRegex(ValueError, 'DewfordTown to Route106'):
            journey(grids, north=True)


if __name__ == '__main__':
    unittest.main()
