"""Keep the summit rehearsal and report separate from the real valve decision."""
import re
import unittest

from .region_pilot_ptbr import GAME, PT, english


class ChimneyDrill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = (GAME / 'data/maps/Hoenn_MtChimney/scripts.inc').read_text(encoding='utf8')

    def test_original_transition_and_replays(self):
        self.assertEqual(re.findall(r'goto_if_(\w+) VAR_HOENN_STORY, (\d+), Chimney_(\w+)', self.script), [
            ('lt', '9', 'Wait'), ('eq', '10', 'Drill'), ('eq', '11', 'Pass'), ('ge', '12', 'Safe')])
        self.assertEqual(re.findall(r'(?m)^\s*setvar (.*)$', self.script), ['VAR_HOENN_STORY, 10'])
        self.assertNotRegex(self.script, r'(?m)^\s*(giveitem|additem|setflag|clearflag|warp)\b')

    def test_choices_return_control(self):
        for prompt, yes, no in [('Drill', 'Blue', 'Red'), ('Tracks', 'Pass', 'Report')]:
            self.assertIn(f'msgbox Chimney_Text_{prompt}, MSGBOX_YESNO\n'
                          f'\tgoto_if_ne VAR_RESULT, YES, Chimney_{no}\n'
                          f'\tmsgbox Chimney_Text_{yes}, MSGBOX_DEFAULT', self.script)
            self.assertIn(f'Chimney_{no}:\n\tmsgbox Chimney_Text_{no}, MSGBOX_DEFAULT\n'
                          '\tgoto Chimney_End', self.script)
        self.assertIn('Chimney_End:\n\trelease\n\tend', self.script)

    def test_two_pages_in_both_languages(self):
        source = english()
        for name in ('Drill', 'Blue', 'Red', 'Tracks', 'Pass', 'Report'):
            label = 'Chimney_Text_' + name
            for text in (source[label], PT[label]):
                self.assertEqual(text.count('\\p'), 1, label)
