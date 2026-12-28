"""Check Dive landing cells against the installed map and metatile data."""
import json
import struct
import unittest

if __package__:
    from . import test_region_coast as fixtures
else:
    import test_region_coast as fixtures


def grid(name):
    header = json.loads((fixtures.GAME / f'data/maps/Hoenn_{name}/map.json').read_text())
    layout = fixtures.CoastTests.layouts[header['layout']]
    cells = {}
    for index, (block,) in enumerate(struct.iter_unpack(
            '<H', (fixtures.GAME / layout['blockdata_filepath']).read_bytes())):
        if block & 0xC00:
            continue
        tile = block & 0x3FF
        atlas = layout['primary_tileset' if tile < 640 else 'secondary_tileset']
        attr = fixtures.CoastTests.tilesets[atlas][tile if tile < 640 else tile - 640]
        x, y = index % layout['width'], index // layout['width']
        cells[x, y] = (block >> 12, attr & 0x1FF)
    return header, cells


class UnderwaterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.CoastTests.setUpClass()

    def test_dive_and_emerge_match(self):
        for route, expected in [(124, 188), (126, 1349), (127, 1036), (128, 491)]:
            with self.subTest(route=route):
                _, surface = grid(f'Route{route}')
                _, seabed = grid(f'Underwater_Route{route}')
                dive = {pos for pos, cell in surface.items() if cell == (1, 0x12)}
                # Walkable ocean floor. Exclude overhead rocks and the cave warp.
                # Elevation zero is a wildcard at two cells in Route 127.
                emerge = {pos for pos, cell in seabed.items() if cell in ((3, 0), (0, 0))}
                self.assertEqual(len(dive), expected)
                self.assertEqual(dive, emerge)
                self.assertLessEqual({attr for _, attr in seabed.values()}, {0, 0x19, 0x60})

    def test_seafloor_passage(self):
        route, outer = grid('Underwater_Route128')
        chamber, floor = grid('Underwater_SeafloorCavern')
        entrance, shore = grid('SeafloorCavern_Entrance')
        self.assertEqual(outer[38, 27], (3, 0))
        self.assertEqual(outer[38, 26], (3, 0x60))
        self.assertEqual(floor[6, 7][1], 0x65)
        self.assertEqual(floor[6, 5][1], 0)
        self.assertEqual(shore[10, 17], (1, 0x12))
        self.assertEqual(route['warp_events'][0]['dest_map'], chamber['id'])
        self.assertEqual(chamber['warp_events'][0]['dest_map'], route['id'])
        self.assertIn(('emerge', entrance['id']), {(c['direction'], c['map']) for c in chamber['connections']})
        rooms = [grid(f'SeafloorCavern_Room{i}') for i in range(1, 10)]
        for header, cells in [(entrance, shore), *rooms]:
            self.assertTrue(header['warp_events'])
            for warp in header['warp_events']:
                self.assertIn(cells[warp['x'], warp['y']][1], (0x60, 0x65), header['id'])

    def test_sootopolis_passage(self):
        route, outer = grid('Underwater_Route126')
        cave, inner = grid('Underwater_SootopolisCity')
        _, city = grid('SootopolisCity')
        self.assertEqual(outer[45, 66], (3, 0))
        self.assertEqual(outer[45, 65][1], 0x60)
        self.assertEqual(inner[9, 8][1], 0x65)
        self.assertEqual(inner[9, 7], (3, 0))
        self.assertEqual(inner[9, 6], (3, 0))
        self.assertEqual(city[29, 53], (1, 0x12))
        for origin, dest, pos in ((route, cave, (45, 65)), (cave, route, (9, 8))):
            warp = origin['warp_events'][0]
            self.assertEqual((warp['x'], warp['y']), pos)
            self.assertEqual((warp['dest_map'], int(warp['dest_warp_id'])), (dest['id'], 0))


if __name__ == '__main__':
    unittest.main()
