"""Check the packed FireRed hidden-item slot and the Route 108 interaction tile."""
import json
from pathlib import Path
import re
import struct
import unittest


GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
FLAG = 'FLAG_HIDDEN_ITEM_HOENN_ROUTE108_RARE_CANDY'


class HiddenItemTests(unittest.TestCase):
    def test_route109_hidden_items_have_distinct_flags(self):
        header = json.loads((GAME / 'data/maps/Hoenn_Route109/map.json').read_text())
        items = [e for e in header['bg_events'] if e['type'] == 'hidden_item']
        self.assertEqual([(e['x'], e['y'], e['item']) for e in items], [
            (16, 23, 'ITEM_REVIVE'), (33, 5, 'ITEM_HEART_SCALE'), (9, 10, 'ITEM_GREAT_BALL'),
            (28, 20, 'ITEM_ETHER'), (13, 16, 'ITEM_HEART_SCALE'), (8, 42, 'ITEM_HEART_SCALE')])
        flags = (GAME / 'include/constants/flags.h').read_text(encoding='utf-8')
        slots = re.findall(r'#define (\w+)\s+\(FLAG_HIDDEN_ITEMS_START \+\s*(\d+)\)', flags)
        for index, event in enumerate(items, 192):
            self.assertEqual([name for name, slot in slots if int(slot) == index], [event['flag']])
            self.assertEqual((event['quantity'], event['underfoot']), (1, False))
        self.assertEqual(len({event['flag'] for event in items}), 6)

    def test_candy_has_a_unique_persistent_flag(self):
        text = (GAME / 'include/constants/flags.h').read_text(encoding='utf-8')
        start = int(re.search(r'#define FLAG_HIDDEN_ITEMS_START\s+(\d+)', text)[1])
        slots = re.findall(r'#define (\w+)\s+\(FLAG_HIDDEN_ITEMS_START \+\s*(\d+)\)', text)
        self.assertEqual([name for name, slot in slots if int(slot) == 191], [FLAG])
        self.assertEqual(start + 191, 0x4A7)
        self.assertNotRegex(text, r'(?im)^#define \w+\s+(?:0x4a7|1191)\b')
        self.assertNotIn(FLAG, (GAME / 'src/renewable_hidden_items.c').read_text(encoding='utf-8'))
        uses = [p.parent.name for p in (GAME / 'data/maps').glob('*/map.json')
                if FLAG in p.read_text(encoding='utf-8')]
        self.assertEqual(uses, ['Hoenn_Route108'])

    def test_candy_can_be_examined_from_the_north(self):
        header = json.loads((GAME / 'data/maps/Hoenn_Route108/map.json').read_text())
        item, = [event for event in header['bg_events'] if event.get('flag') == FLAG]
        self.assertEqual(item, dict(type='hidden_item', x=38, y=14, elevation=3,
                                    item='ITEM_RARE_CANDY', flag=FLAG, quantity=1, underfoot=False))
        layouts = json.loads((GAME / 'data/layouts/layouts.json').read_text())['layouts']
        layout = next(row for row in layouts if row.get('id') == header['layout'])
        blocks = (GAME / layout['blockdata_filepath']).read_bytes()
        index = layout['width'] * (item['y'] - 1) + item['x']
        cell, = struct.unpack_from('<H', blocks, 2 * index)
        self.assertEqual((cell >> 12, cell >> 10 & 3), (item['elevation'], 0))
        self.assertNotIn((38, 13), [(obj['x'], obj['y']) for obj in header['object_events']])


if __name__ == '__main__':
    unittest.main()
