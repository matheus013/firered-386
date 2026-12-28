"""Directional surface reachability for the sea east of Lilycove."""
from collections import deque
import struct
import unittest

if __package__:
    from . import test_region_coast as fixtures
else:
    import test_region_coast as fixtures


DIRECTIONS = {
    'right': (1, 0), 'left': (-1, 0), 'up': (0, -1), 'down': (0, 1),
}
CURRENTS = {0x50: 'right', 0x51: 'left', 0x52: 'up', 0x53: 'down'}
SURF = {0x10, 0x12, 0x15, *CURRENTS}
START = ('MAP_HOENN_LILYCOVE_CITY', 74, 16)
NORTH = ('MAP_HOENN_ROUTE125', 20, 39)


def load_sea():
    fixtures.CoastTests.setUpClass()
    layouts = fixtures.CoastTests.layouts
    tilesets = fixtures.CoastTests.tilesets
    cells, maps = {}, {}
    names = ['LilycoveCity', 'MossdeepCity', 'PacifidlogTown', 'SlateportCity', 'EverGrandeCity']
    for name in names + [f'Route{i}' for i in range(124, 135)]:
        header, w, h, _, land = fixtures.coast.coastal_grid(fixtures.GAME, layouts, tilesets, 'Hoenn_' + name)
        key = header['id']
        maps[key] = w, h, header['connections']
        layout = layouts[header['layout']]
        occupied = {(obj['x'], obj['y']) for obj in header['object_events'] + header['warp_events']}
        blocks = (fixtures.GAME / layout['blockdata_filepath']).read_bytes()
        for i, (v,) in enumerate(struct.iter_unpack('<H', blocks)):
            pos = i % w, i // w
            if v & 0xC00 or pos in occupied:
                continue
            tile = v & 0x3FF
            table = tilesets[layout['primary_tileset' if tile < 640 else 'secondary_tileset']]
            behavior = table[tile if tile < 640 else tile - 640] & 0x1FF
            if behavior in SURF and v >> 12 == 1:
                cells[(key,) + pos] = behavior
            elif pos in land and v >> 12 == 3:
                cells[(key,) + pos] = 0
    return cells, maps


def neighbors(cell, maps, behavior):
    key, x, y = cell
    w, h, connections = maps[key]
    for direction in ([CURRENTS[behavior]] if behavior in CURRENTS else DIRECTIONS):
        dx, dy = DIRECTIONS[direction]
        u, v = x + dx, y + dy
        if 0 <= u < w and 0 <= v < h:
            yield key, u, v
            continue
        for edge in connections:
            dest = edge['map']
            if edge['direction'] != direction or dest not in maps:
                continue
            width, height, _ = maps[dest]
            if dx:
                yield dest, 0 if dx > 0 else width - 1, v - edge['offset']
            else:
                yield dest, u - edge['offset'], 0 if dy > 0 else height - 1


def reachable(cells, maps, start, allow_landing=False):
    seen = {start}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for dest in neighbors(cell, maps, cells[cell]):
            if dest in seen or dest not in cells or (not allow_landing and not cells[dest]):
                continue
            seen.add(dest)
            queue.append(dest)
    return seen


class EastCoastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells, cls.maps = load_sea()

    def test_route125_connected_by_surf_both_ways(self):
        self.assertTrue(NORTH in reachable(self.cells, self.maps, START))
        self.assertTrue(START in reachable(self.cells, self.maps, NORTH))

    def test_ever_grande_waterfall_requires_more_than_surf(self):
        city = 'MAP_HOENN_EVER_GRANDE_CITY'
        base, summit = (city, 20, 68), (city, 20, 59)
        reached = reachable(self.cells, self.maps, START)
        self.assertIn(base, reached)
        self.assertIn(START, reachable(self.cells, self.maps, base))
        self.assertIn(summit, self.cells)
        self.assertNotIn(summit, reached)

    def test_route125_isolated_without_mossdeep(self):
        without_city = dict(self.maps)
        del without_city['MAP_HOENN_MOSSDEEP_CITY']
        self.assertFalse(NORTH in reachable(self.cells, without_city, START, True))

    def test_westbound_currents_with_landings(self):
        self.assertTrue(CURRENTS.keys() <= set(self.cells.values()))
        reached = reachable(self.cells, self.maps, START, True)
        self.assertTrue(('MAP_HOENN_SLATEPORT_CITY', 19, 20) in reached)
        self.assertEqual({cell[0] for cell in reached}, set(self.maps))


if __name__ == '__main__':
    unittest.main()
