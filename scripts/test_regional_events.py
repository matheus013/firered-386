"""Regressions for the regional story markers and the 100-map event inventory."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'games/super-fire-red'
MAPS = GAME / 'data/maps'


def script(name):
    return (MAPS / name / 'scripts.inc').read_text(encoding='utf8')


class RegionalEvents(unittest.TestCase):
    def test_manifest_matches_script_bindings(self):
        doc = (ROOT / 'docs/REGIONAL_EVENTS.md').read_text(encoding='utf8')
        rows = re.findall(r'^\| \[((?:Johto|Hoenn)_\w+)\]\([^)]*\) \| (.+) \|$', doc, re.M)
        self.assertEqual(len(rows), 100)
        self.assertEqual(len(set(name for name, _ in rows)), 100)
        self.assertEqual(sum(name.startswith('Johto_') for name, _ in rows), 32)
        for name, line in rows:
            with self.subTest(name=name):
                area = json.loads((MAPS / name / 'map.json').read_bytes())
                handlers = {obj['script'] for kind in ('object_events','coord_events','bg_events')
                            for obj in area[kind] if obj.get('script', '0x0') != '0x0'}
                self.assertTrue(handlers)
                self.assertEqual(handlers, set(re.findall(r'`(\w+)`', line)))

    def test_johto_story_markers(self):
        lab = script('Johto_NewBarkTown_Lab')
        self.assertIn('setvar VAR_JOHTO_STORY, 1', lab)
        self.assertIn('setvar VAR_JOHTO_STORY, 2', lab)
        rival = script('Johto_NewBarkTown')
        for starter in ['Chikorita', 'Cyndaquil', 'Totodile']:
            block = rival.split('_Vs'+starter+'::', 1)[1].split('::', 1)[0]
            self.assertLess(block.index('trainerbattle'), block.index('setvar VAR_JOHTO_STORY, 3'))
        gate = script('Johto_ReceptionGate')
        self.assertIn('call JohtoLeague_Record', script('PokemonLeague_HallOfFame'))
        record = gate.split('JohtoLeague_Record::')[1].split('JohtoLeague_Done:')[0]
        self.assertLess(record.index('call JohtoLeague_Check'), record.index('setvar VAR_JOHTO_STORY, 4'))

    def test_epilogue_checks_real_quest_endpoints(self):
        store = script('Johto_GoldenrodCity_DepartmentStore_6F')
        sources = '\n'.join(p.read_text(encoding='utf8') for p in MAPS.glob('*/scripts.inc'))
        for var, end in [('VAR_JOHTO_STORY', 4), ('VAR_HOENN_STORY', 19),
                         ('VAR_REGIONAL_REPORTS', 4), ('VAR_0x40CB', 5),
                         ('VAR_0x40E3', 4), ('VAR_0x40CC', 6), ('VAR_0x40D1', 3)]:
            with self.subTest(var=var):
                self.assertIn(f'goto_if_lt {var}, {end}, DispatchDesk', store)
                self.assertRegex(sources, rf'setvar {var}, {end}\b')

    def test_bilingual_catalog(self):
        folder = GAME / 'hack-data/localization'
        full = json.loads((folder / 'region_pilot_ptbr.json').read_bytes())
        extras = json.loads((folder / 'regional_events_ptbr.json').read_bytes())
        for en, pt in extras.items():
            with self.subTest(en=en):
                self.assertTrue(pt.strip())
                self.assertEqual(full[en], pt)
                self.assertEqual(sorted(re.findall(r'{[^}]+}', en)), sorted(re.findall(r'{[^}]+}', pt)))


if __name__ == '__main__':
    unittest.main()
