"""Targeted checks for the optional school recording in Goldenrod."""
import json
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


class VioletTapeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = GAME / 'data/maps/Johto_GoldenrodCity_RadioTower_2F'
        cls.script = (cls.folder / 'scripts.inc').read_text(encoding='utf8')
        cls.tape = cls.script.split('VioletTape_Play:\n')[1].split('VioletTape_Text_Intro::')[0]

    def test_interview_unlock_keeps_prior_hint(self):
        guide = json.loads((self.folder / 'map.json').read_text(encoding='utf8'))['object_events'][0]
        self.assertIn(guide['script'] + '::\n\tgoto_if_set FLAG_UNUSED_0x4AF, VioletTape_Play\n'
                      '\tgoto_if_lt VAR_0x402D, 3, StudioWire_Normal\n'
                      '\tgoto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, StudioWire_Tune\n'
                      'StudioWire_Normal:\n'
                      '\tmsgbox Johto_GoldenrodCity_RadioTower_2F_Text_Hint, MSGBOX_NPC\n\tend', self.script)
        self.assertNotRegex(self.tape, r'\b(setvar|setflag|clearflag|additem|giveitem|trainerbattle)\b')

    def test_invasion_dispatch(self):
        wire = self.script.split('StudioWire_Tune:\n')[1].split('StudioWire_Text_Choice::')[0]
        self.assertIn('msgbox StudioWire_Text_Choice, MSGBOX_YESNO\n'
                      '\tgoto_if_ne VAR_RESULT, YES, StudioWire_Route\n'
                      '\tgoto_if_defeated TRAINER_JOHTO_ROCKET_SCOUT, StudioWire_Admin\n'
                      '\tmsgbox StudioWire_Text_Scout, MSGBOX_DEFAULT\n\tgoto StudioWire_End', wire)
        self.assertIn('StudioWire_Admin:\n\tmsgbox StudioWire_Text_Admin, MSGBOX_DEFAULT\n'
                      '\tgoto StudioWire_End', wire)
        self.assertIn('StudioWire_Route:\n\tmsgbox StudioWire_Text_Route, MSGBOX_DEFAULT\n'
                      'StudioWire_End:\n\trelease\n\tend', wire)
        self.assertNotRegex(wire, r'\b(setvar|setflag|clearflag|additem|giveitem|trainerbattle)\b')
        source = english()
        for label in ('Choice', 'Scout', 'Admin', 'Route'):
            key = 'StudioWire_Text_' + label
            self.assertEqual(source[key].count(r'\p'), 1)
            self.assertEqual(PT[key].count(r'\p'), 1)

    def test_cry_precedes_question_and_both_choices_release(self):
        self.assertIn('playmoncry SPECIES_MAGIKARP, CRY_MODE_NORMAL\n\twaitmoncry\n'
                      '\tmsgbox VioletTape_Text_Question, MSGBOX_YESNO\n'
                      '\tgoto_if_ne VAR_RESULT, YES, VioletTape_Retry', self.tape)
        success, retry = self.tape.split('VioletTape_Retry:\n')
        for body, label in ((success, 'Correct'), (retry, 'Retry')):
            self.assertIn(f'msgbox VioletTape_Text_{label}, MSGBOX_DEFAULT\n\trelease\n\tend', body)

    def test_bilingual_text(self):
        source = english()
        for label in ('Intro', 'Question', 'Correct', 'Retry'):
            key = 'VioletTape_Text_' + label
            self.assertTrue(source[key] and PT[key])
            self.assertEqual(source[key].count(r'\p'), PT[key].count(r'\p'))


if __name__ == '__main__':
    unittest.main()
