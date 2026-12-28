"""Verify the new Johto route entrances, their reverse warps and walking corridors."""
from collections import deque
import struct
import unittest

if __package__:
    from .test_johto_connectivity import GAME, MAPS, LAYOUTS, attributes
else:
    from test_johto_connectivity import GAME, MAPS, LAYOUTS, attributes


def grid(name, tiles):
    layout = LAYOUTS[MAPS['MAP_JOHTO_' + name]['layout']]
    primary = tiles[layout['primary_tileset']]
    secondary = tiles[layout['secondary_tileset']]
    width = layout['width']
    blocks = (GAME / layout['blockdata_filepath']).read_bytes()
    for i, (block,) in enumerate(struct.iter_unpack('<H', blocks)):
        tile = block & 1023
        behavior = primary[tile] if tile < 640 else secondary[tile - 640]
        if not block & 0xc00 and behavior in (0, 2, 8, 0x17, 0x21, 0x2a, 0x60, 0x61, 0x63, 0x65):
            yield (i % width, i // width), block >> 12


def reaches(cells, start, goal):
    if start not in cells:
        return False
    queue = deque([(start, cells[start])])
    seen = set(queue)
    while queue:
        (x, y), z = queue.popleft()
        if (x, y) == goal:
            return True
        for pos in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if pos not in cells:
                continue
            height = cells[pos]
            # FireRed accepts elevation 0, and keeps the incoming height over bridges.
            if z and height not in (0, 15, z):
                continue
            state = pos, z if height == 15 else height
            if state not in seen:
                queue.append(state)
                seen.add(state)
    return False


class JohtoRoutes(unittest.TestCase):
    def test_layout_capacity_and_warp_pairs(self):
        for name in ('ROUTE28', 'ROUTE47', 'ROUTE48', 'RECEPTION_GATE', 'CLIFF_EDGE_GATE', 'CLIFF_EDGE_CAVE'):
            header = MAPS['MAP_JOHTO_' + name]
            layout = LAYOUTS[header['layout']]
            self.assertLessEqual((layout['width'] + 15) * (layout['height'] + 14), 0x2800)
            self.assertEqual((GAME / layout['blockdata_filepath']).stat().st_size,
                             2 * layout['width'] * layout['height'])
            for i, w in enumerate(header['warp_events']):
                back = MAPS[w['dest_map']]['warp_events'][int(w['dest_warp_id'])]
                self.assertEqual((back['dest_map'], int(back['dest_warp_id'])), (header['id'], i))

    def test_walk_between_entrances(self):
        tiles = dict(attributes())
        for name, start, end in (
            ('ROUTE26NORTH', (24, 29), (12, 6)),
            ('RECEPTION_GATE', (11, 19), (1, 9)),
            ('ROUTE28', (53, 13), (52, 13)),
            ('CIANWOOD_CITY', (31, 46), (14, 36)),
            ('CLIFF_EDGE_GATE', (26, 10), (6, 26)),
            ('ROUTE47', (106, 32), (85, 33)),
            ('CLIFF_EDGE_CAVE', (34, 11), (32, 8)),
            ('CLIFF_EDGE_CAVE', (8, 8), (10, 11)),
            ('ROUTE47', (85, 28), (55, 0)),
            ('ROUTE48', (36, 31), (22, 0)),
        ):
            with self.subTest(name=name, start=start, end=end):
                cells = dict(grid(name, tiles))
                self.assertTrue(reaches(cells, start, end) and reaches(cells, end, start))


if __name__ == '__main__':
    unittest.main()
