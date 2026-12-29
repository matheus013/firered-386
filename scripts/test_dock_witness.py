"""Check the two Slateport suspects against the actual shipyard map."""
import json
import re
import unittest

from .region_pilot_ptbr import GAME, PT, english


class DockWitnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        maps = GAME / 'data/maps'
        source = (maps / 'Hoenn_SlateportCity/scripts.inc').read_text(encoding='utf8')
        cls.script = source.split('Hoenn_SlateportCity_EventScript_Object5::')[1].split(
            'Hoenn_SlateportCity_EventScript_Object6::')[0]
        layout = json.loads((maps / 'Hoenn_SlateportCity_SternsShipyard_2F/map.json').read_text())
        cls.objects = {obj['script']: obj for obj in layout['object_events']}

    def test_only_during_scout_battles(self):
        start, choice = self.script.split('DockWitness_Ask:\n')
        self.assertEqual(re.findall(r'goto_if_eq VAR_HOENN_STORY, (\d+), DockWitness_Ask', start),
                         ['7', '8'])
        self.assertIn('Hoenn_SlateportCity_Text_SeaweedFullOfLife, MSGBOX_NPC', start)
        self.assertIn('goto_if_ne VAR_RESULT, YES, DockWitness_Location', choice)
        self.assertIn('goto_if_eq VAR_HOENN_STORY, 8, DockWitness_Charts\n'
                      '\tmsgbox DockWitness_Text_Beacon, MSGBOX_DEFAULT', choice)
        self.assertIn('DockWitness_End:\n\trelease\n\tend', choice)
        self.assertNotRegex(choice, r'(?m)^\s*(setvar|setflag|additem|trainerbattle)\b')

    def test_order_and_disguises(self):
        aqua = self.objects['Hoenn_Scouts_Aqua']
        magma = self.objects['Hoenn_Scouts_Magma']
        self.assertEqual(aqua['graphics_id'], 'OBJ_EVENT_GFX_SAILOR')
        self.assertEqual(magma['graphics_id'], 'OBJ_EVENT_GFX_HIKER')
        self.assertLess(aqua['x'], magma['x'])
        self.assertLess(aqua['x'], self.objects['Hoenn_SlateportCity_SternsShipyard_2F_Navigator']['x'])

    def test_bilingual_hints(self):
        for table, first, second in ((english(), 'sailor', 'hiker'), (PT, 'marinheiro', 'montanhista')):
            self.assertIn('DockWitness_Text_Ask', table)
            self.assertIn(first, table['DockWitness_Text_Beacon'])
            self.assertIn(second, table['DockWitness_Text_Charts'])
            self.assertIn('STERN', table['DockWitness_Text_Location'])
