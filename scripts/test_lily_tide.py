"""Check the optional Lilycove advice against the two hideout objectives."""
import json
import re
import unittest

from .region_pilot_ptbr import GAME, PT, english


class LilyTideTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps = GAME / 'data/maps'
        source = (cls.maps / 'Hoenn_LilycoveCity/scripts.inc').read_text(encoding='utf8')
        cls.script = source.split('Hoenn_LilycoveCity_EventScript_Object6::')[1].split(
            'Hoenn_LilycoveCity_EventScript_Object7::')[0]

    def test_bounded_advice_and_original_dialogue(self):
        self.assertEqual(re.findall(r'goto_if_eq VAR_HOENN_STORY, (\d+), LilyTide_Offer',
                                    self.script), ['12', '13'])
        self.assertIn('msgbox Hoenn_LilycoveCity_Text_SeaRemainsForeverYoung, MSGBOX_NPC\n\tend',
                      self.script)
        self.assertIn('goto_if_ne VAR_RESULT, YES, LilyTide_Memory', self.script)
        self.assertIn('goto_if_eq VAR_HOENN_STORY, 13, LilyTide_Vent', self.script)
        self.assertIn('LilyTide_End:\n\trelease\n\tend', self.script)
        self.assertNotRegex(self.script, r'(?m)^\s*(setvar|setflag|giveitem|trainerbattle|warp)\b')

    def test_scientists_and_story_transitions(self):
        for area, label, next_stage in [('Hoenn_AquaHideout_1F', 'Aqua_Log', 13),
                                        ('Hoenn_MagmaHideout_4F', 'Magma_Valve', 14)]:
            folder = self.maps / area
            objects = json.loads((folder / 'map.json').read_text(encoding='utf8'))['object_events']
            self.assertTrue(any(o['script'] == label and o['graphics_id'] == 'OBJ_EVENT_GFX_SCIENTIST'
                                for o in objects))
            self.assertIn(f'setvar VAR_HOENN_STORY, {next_stage}',
                          (folder / 'scripts.inc').read_text(encoding='utf8'))

    def test_bilingual_destinations(self):
        for table in (english(), PT):
            for key in ('Offer', 'Crate', 'Vent', 'Memory'):
                self.assertEqual(table['LilyTide_Text_' + key].count(r'\p'), 1)
            self.assertRegex(table['LilyTide_Text_Crate'], r'(?s)AQUA HIDEOUT.*1F')
            self.assertRegex(table['LilyTide_Text_Vent'], r'(?s)JAGGED PASS.*4F.*MAGMA HIDEOUT')
