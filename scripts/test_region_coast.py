"""Check both city approaches, including disconnected beach regressions."""
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys
import unittest
from unittest.mock import patch

GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
spec = importlib.util.spec_from_file_location('coast', GAME / 'scripts/region_water_cases.py')
coast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coast)


class CoastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layouts = {row['id']: row for row in json.loads(
            (GAME / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in row}
        folder = GAME / 'src/data/tilesets'
        attrs = {symbol: path for symbol, path in re.findall(
            r'const u32 (\w+)\[\] = INCBIN_U32\("([^"]+)"', (folder / 'metatiles.h').read_text())}
        cls.tilesets = {}
        for name, body in re.findall(r'const struct Tileset (gTileset_HoennPilot\w+) =\s*\{(.*?)\};',
                                     (folder / 'headers.h').read_text(), re.S):
            symbol = re.search(r'\.metatileAttributes = (\w+)', body)[1]
            cls.tilesets[name] = [v for v, in struct.iter_unpack('<I', (GAME / attrs[symbol]).read_bytes())]

    def test_installed_corridor(self):
        coast.check_dewford_corridor(GAME, self.layouts, self.tilesets)

    def test_journey_inputs_do_not_skip_cells(self):
        spec = importlib.util.spec_from_file_location('path_plan', GAME / 'scripts/dewford_path.py')
        plan = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'region_water_cases': coast}):
            spec.loader.exec_module(plan)
        steps = plan.dewford_path(GAME, self.layouts, self.tilesets)
        self.assertEqual(steps[0][:2], ('UP', 'SURF'))
        current, x, y = 'MAP_HOENN_DEWFORD_TOWN', 19, 10
        boundaries = []
        delta = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}
        for key, mode, dest, nx, ny, surfing in steps:
            if mode == 'MAP':
                boundaries.append((current, x, y, key, dest, nx, ny))
            else:
                dx, dy = delta[key]
                self.assertEqual((current, x + dx, y + dy), (dest, nx, ny))
            current, x, y = dest, nx, ny
        self.assertEqual(boundaries, [
            ('MAP_HOENN_DEWFORD_TOWN', 19, 9, 'RIGHT', 'MAP_HOENN_ROUTE107', 0, 9),
            ('MAP_HOENN_ROUTE107', 59, 9, 'RIGHT', 'MAP_HOENN_ROUTE108', 0, 9),
            ('MAP_HOENN_ROUTE108', 59, 9, 'RIGHT', 'MAP_HOENN_ROUTE109', 0, 49),
            ('MAP_HOENN_ROUTE109', 20, 0, 'UP', 'MAP_HOENN_SLATEPORT_CITY', 20, 59),
        ])
        self.assertEqual(steps[-1][2:], ('MAP_HOENN_SLATEPORT_CITY', 19, 20, 0))

    def test_disconnected_shores_and_sea(self):
        original = coast.coastal_grid
        for blocked in ('Hoenn_DewfordTown', 'Hoenn_Route108', 'Hoenn_SlateportCity'):
            def grid(game, layouts, tilesets, name):
                header, width, height, water, land = original(game, layouts, tilesets, name)
                if name == blocked:
                    if name == 'Hoenn_Route108':
                        water = {(x, y) for x, y in water if x != width // 2}
                    else:
                        center = (2, 11) if name == 'Hoenn_DewfordTown' else (19, 20)
                        land.difference_update(coast.adjacent(center))
                return header, width, height, water, land

            with self.subTest(blocked=blocked), patch.object(coast, 'coastal_grid', grid):
                with self.assertRaises(ValueError):
                    coast.check_dewford_corridor(GAME, self.layouts, self.tilesets)
