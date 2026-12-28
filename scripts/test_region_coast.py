"""Check both city approaches, including disconnected beach regressions."""
import importlib.util
import json
from pathlib import Path
import re
import struct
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
