"""Ensure that the dedicated Johto NPC palettes never compete on a map."""
import json
from pathlib import Path
import re
import unittest

from PIL import Image
from import_npc_sprite import SPECIAL, jasc

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'games/super-fire-red'


class SpecialNpcPaletteTests(unittest.TestCase):
    def test_special_slot_is_exclusive(self):
        folder = GAME / 'src/data/object_events'
        info = (folder / 'object_event_graphics_info.h').read_text(encoding='utf8')
        pointers = (folder / 'object_event_graphics_info_pointers.h').read_text(encoding='utf8')
        entries = dict(re.findall(r'const struct ObjectEventGraphicsInfo (\w+) =\s*\{(.*?)\};', info, re.S))
        special = {}
        for gid, symbol in re.findall(r'\[(OBJ_EVENT_GFX_\w+)\]\s*=\s*&(\w+)', pointers):
            body = entries.get(symbol, '')
            if '.paletteSlot = PALSLOT_NPC_SPECIAL,' in body:
                special[gid] = re.search(r'\.paletteTag = (\w+)', body)[1]
        expected = {'OBJ_EVENT_GFX_' + key: value[2] for key, value in SPECIAL.items()}
        self.assertEqual({key: special.get(key) for key in expected}, expected)
        seen = set()
        for path in (GAME / 'data/maps').glob('*/map.json'):
            header = json.loads(path.read_text(encoding='utf8'))
            ids = {obj['graphics_id'] for obj in header.get('object_events', [])}
            if ids.intersection(expected):
                self.assertEqual(len({special[key] for key in ids.intersection(special)}), 1, path.parent.name)
                seen.update(ids.intersection(expected))
        self.assertEqual(seen, set(expected))

    def test_source_indices_and_palettes(self):
        audit = json.loads((ROOT / 'docs/map-audits/pilot-sprites.json').read_text())['sprites']
        root = GAME / 'graphics/object_events'
        for key, (_, filename, tag) in SPECIAL.items():
            entry = audit['OBJ_EVENT_GFX_' + key]
            self.assertEqual(entry['palette_tag'], tag)
            colors = jasc(root / 'palettes' / (filename + '.pal'))
            self.assertNotIn(None, colors)
            with Image.open(root / 'pics/people' / (key.lower() + '.png')) as sheet:
                self.assertEqual(sheet.size, (160, 32))
                self.assertEqual(sheet.getpalette()[:48], [v for rgb in colors for v in rgb])
                self.assertEqual(sheet.crop((0, 0, 16, 32)).tobytes(), sheet.crop((144, 0, 160, 32)).tobytes())
                self.assertEqual(entry['mean_squared_rgb_error_per_pixel'], 0)
