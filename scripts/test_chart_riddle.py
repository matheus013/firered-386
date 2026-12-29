"""Verify the chart clue follows the researcher without changing quest state."""
import re
import unittest

from .region_pilot_ptbr import GAME, PT, english


class ChartRiddleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        maps = GAME / 'data/maps'
        city = (maps / 'Hoenn_SlateportCity/scripts.inc').read_text(encoding='utf8')
        cls.script = city.split('Hoenn_SlateportCity_EventScript_Object6::')[1].split(
            'Hoenn_SlateportCity_EventScript_Object7::')[0]
        cls.summit = (maps / 'Hoenn_MtChimney/scripts.inc').read_text(encoding='utf8')

    def test_recovered_chart_window(self):
        self.assertEqual(re.findall(r'goto_if_eq VAR_HOENN_STORY, (\d+), ChartRiddle_Ask', self.script),
                         ['9', '10'])
        self.assertIn('Hoenn_SlateportCity_Text_HowTownIsBornAndGrows, MSGBOX_NPC', self.script)
        self.assertIn('goto_if_lt VAR_HOENN_STORY, 9, Chimney_Wait', self.summit)
        self.assertIn('setvar VAR_HOENN_STORY, 10', self.summit)
        self.assertIn('goto_if_eq VAR_HOENN_STORY, 11, Chimney_Pass', self.summit)

    def test_choices_are_replayable(self):
        self.assertIn('goto_if_ne VAR_RESULT, YES, ChartRiddle_Trace\n'
                      '\tgoto_if_eq VAR_HOENN_STORY, 10, ChartRiddle_Vent\n'
                      '\tmsgbox ChartRiddle_Text_Summit, MSGBOX_DEFAULT', self.script)
        self.assertIn('ChartRiddle_End:\n\trelease\n\tend', self.script)
        self.assertNotRegex(self.script, r'(?m)^\s*(setvar|setflag|giveitem|trainerbattle|warp)\b')

    def test_chart_in_both_languages(self):
        for table in (english(), PT):
            self.assertIn('crater', table['ChartRiddle_Text_Circle'])
            self.assertIn('112', table['ChartRiddle_Text_Summit'])
            self.assertIn('128', table['ChartRiddle_Text_Vent'])
            self.assertIn('MT. CHIMNEY', table['ChartRiddle_Text_Trace'])
