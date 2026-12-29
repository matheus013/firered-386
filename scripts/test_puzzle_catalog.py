"""Check the documented regional puzzle sites against scripts loaded by FireRed."""
from pathlib import Path
import json
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'games/super-fire-red'
MAPS = GAME / 'data/maps'
DOC = ROOT / 'docs/PUZZLES.md'


def catalog():
    for line in DOC.read_text(encoding='utf8').splitlines():
        if line.startswith(('| Johto_', '| Hoenn_')):
            name, description, checks, runner = map(str.strip, line.strip('|').split('|'))
            yield name, description, checks.split(), runner


def event_labels(data):
    return {event['script'] for kind in ('object_events', 'coord_events', 'bg_events')
            for event in data[kind] if event.get('script') not in (None, '0', 'NULL')}


class PuzzleCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps = {p.parent.name: json.loads(p.read_bytes()) for p in MAPS.glob('*_*/map.json')
                    if p.parent.name.startswith(('Johto_', 'Hoenn_'))}
        cls.sites = list(catalog())
        cls.gyms = {name for name in cls.maps if '_Gym' in name}
        cls.caves = {name for name, data in cls.maps.items()
                     if data['map_type'] == 'MAP_TYPE_UNDERGROUND'}

    def test_scope(self):
        listed = [row[0] for row in self.sites]
        self.assertEqual(len(listed), len(set(listed)))
        self.assertGreaterEqual(len(listed), 49)
        self.assertFalse(self.gyms.difference(listed))
        for region, count in [('Johto', 53), ('Hoenn', 75)]:
            towns = {name.split('_Gym')[0] for name in self.gyms if name.startswith(region)}
            self.assertEqual(len(towns), 8)
            self.assertGreaterEqual(sum(name.startswith(region) for name in self.caves), count)

    def test_documented_mechanics(self):
        for name, description, checks, runner in self.sites:
            with self.subTest(name=name):
                data = self.maps[name]
                self.assertTrue(description and checks)
                self.assertTrue((GAME / 'scripts' / f'test_{runner}.py').is_file(), runner)
                for check in checks:
                    if '=' in check:
                        kind, count = check.split('=')
                        self.assertEqual(len(data[kind + '_events']), int(count))
                    else:
                        self.assertIn(check, event_labels(data))

    def test_events_resolve_in_compiled_sources(self):
        # Shoal Cave shares one investigator between the low and high tide maps.
        includes = (GAME / 'data/event_scripts.s').read_text(encoding='utf8')
        labels = set()
        for name in re.findall(r'^\s*\.include "data/maps/([^/]+)/scripts.inc"', includes, re.M):
            text = (MAPS / name / 'scripts.inc').read_text(encoding='utf8')
            labels.update(re.findall(r'^(\w+)::', text, re.M))
        for name in self.caves | self.gyms | {row[0] for row in self.sites}:
            with self.subTest(name=name):
                self.assertFalse(event_labels(self.maps[name]) - labels)


if __name__ == '__main__':
    unittest.main()
