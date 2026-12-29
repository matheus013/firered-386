"""Verify Goldenrod's restored radio leaves regional progression intact."""
import json
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


class RadioReturn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = GAME / 'data/maps/Johto_GoldenrodCity_RadioTower_1F'
        cls.guide = json.loads((folder / 'map.json').read_text(encoding='utf8'))['object_events'][0]
        cls.script = (folder / 'scripts.inc').read_text(encoding='utf8')
        cls.branch = cls.script.split('RadioDesk_Default:\n')[1].split('RadioDesk_Text_Return::')[0]

    def test_invasion_and_epilogue_gates(self):
        self.assertIn(self.guide['script'] + '::', self.script)
        self.assertIn('goto_if_eq VAR_HOENN_STORY, 18, RadioDesk_Broadcast', self.script)
        self.assertTrue(self.branch.startswith(
            '\tgoto_if_ge VAR_HOENN_STORY, 18, RadioDesk_Quiz\n'
            '\tgoto_if_lt VAR_0x402D, 3, RadioDesk_Quiz\n'
            '\tgoto_if_defeated TRAINER_JOHTO_ROCKET_ADMIN, RadioDesk_Return\n'
            'RadioDesk_Quiz:\n\tmsgbox Johto_GoldenrodCity_RadioTower_1F_Text_Hint, MSGBOX_NPC'))

    def test_choices_release_without_progress(self):
        self.assertIn('msgbox RadioDesk_Text_Return, MSGBOX_YESNO\n'
                      '\tgoto_if_ne VAR_RESULT, YES, RadioDesk_Studio\n'
                      '\tgoto_if_eq VAR_0x402E, 1, RadioDesk_Calm\n'
                      '\tmsgbox RadioDesk_Text_Waves, MSGBOX_DEFAULT\n\tgoto RadioDesk_End', self.branch)
        self.assertIn('RadioDesk_Calm:\n\tmsgbox RadioDesk_Text_Calm, MSGBOX_DEFAULT\n'
                      '\tgoto RadioDesk_End', self.branch)
        self.assertIn('RadioDesk_Studio:\n\tmsgbox RadioDesk_Text_Studio, MSGBOX_DEFAULT\n'
                      'RadioDesk_End:\n\trelease\n\tend', self.branch)
        self.assertNotRegex(self.branch, r'\b(setflag|clearflag|setvar|giveitem|additem|trainerbattle)\b')

    def test_bilingual_pages(self):
        source = english()
        for key in ('Return', 'Studio', 'Waves', 'Calm'):
            label = 'RadioDesk_Text_' + key
            for translation in (source[label], PT[label]):
                self.assertEqual(translation.count(r'\p'), 1)


if __name__ == '__main__':
    unittest.main()
