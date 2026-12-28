"""Check the installed Surf tiles and wild tables independently of the mGBA run."""
import json
from pathlib import Path
import re
import struct
import unittest


GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
COAST = ('DewfordTown', 'Route107', 'Route108', 'Route109', 'SlateportCity')


def read_json(relative):
    return json.loads((GAME / relative).read_text(encoding='utf8'))


def load_attributes():
    folder = GAME / 'src/data/tilesets'
    files = dict(re.findall(r'const u32 (\w+)\[\] = INCBIN_U32\("([^"]+)"',
                            (folder / 'metatiles.h').read_text()))
    for name, body in re.findall(r'const struct Tileset (gTileset_HoennPilot\w+) =\s*\{(.*?)\};',
                                 (folder / 'headers.h').read_text(), re.S):
        symbol = re.search(r'\.metatileAttributes = (\w+)', body)[1]
        yield name, [n for n, in struct.iter_unpack('<I', (GAME / files[symbol]).read_bytes())]


class CoastEncounterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps = [read_json(f'data/maps/Hoenn_{name}/map.json') for name in COAST]

    def test_installed_tables_match_import_and_allow_encounters(self):
        groups = read_json('src/data/wild_encounters.json')['wild_encounter_groups']
        headers = next(g for g in groups if g['label'] == 'gWildMonHeaders' and g['for_maps'])
        weights = next(f['encounter_rates'] for f in headers['fields'] if f['type'] == 'water_mons')
        self.assertEqual(sum(weights), 100)
        self.assertEqual(len(weights), 5)
        imports = read_json('hack-data/region_pilot_encounters.json')['tables']
        for header in self.maps:
            with self.subTest(map=header['id']):
                rows = [r for r in headers['encounters'] if r['map'] == header['id']]
                self.assertEqual(len(rows), 1, 'Missing or shadowed wild encounter header')
                source = [t['row'] for t in imports if t['row']['map'] == header['id']]
                self.assertEqual(len(source), 1)
                water = rows[0]['water_mons']
                self.assertEqual(water, source[0]['water_mons'])
                self.assertGreater(water['encounter_rate'], 0)
                self.assertEqual(len(water['mons']), len(weights))
                for slot in water['mons']:
                    self.assertNotIn(slot['species'], ('', 'SPECIES_NONE'))
                    self.assertTrue(1 <= slot['min_level'] <= slot['max_level'] <= 100)

    def test_traversable_water_has_water_encounter_bits(self):
        # Surf behavior and encounter type are separate fields in FireRed.
        layouts = {l['id']: l for l in read_json('data/layouts/layouts.json')['layouts'] if 'id' in l}
        attrs = dict(load_attributes())
        for header in self.maps:
            with self.subTest(map=header['id']):
                layout = layouts[header['layout']]
                primary, secondary = attrs[layout['primary_tileset']], attrs[layout['secondary_tileset']]
                data = (GAME / layout['blockdata_filepath']).read_bytes()
                checked = 0
                for index, (block,) in enumerate(struct.iter_unpack('<H', data)):
                    if block & 0xC00:
                        continue
                    tile = block & 0x3FF
                    attr = primary[tile] if tile < 640 else secondary[tile - 640]
                    if attr & 0x1FF not in (0x10, 0x12, 0x15):
                        continue
                    checked += 1
                    y, x = divmod(index, layout['width'])
                    self.assertEqual((attr >> 24) & 7, 2, f'Expected TILE_ENCOUNTER_WATER at ({x}, {y})')
                self.assertGreater(checked, 0)


if __name__ == '__main__':
    unittest.main()
