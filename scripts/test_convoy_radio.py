"""Check the optional convoy playback at Mossdeep before the rescue."""
import unittest

from .region_pilot_ptbr import GAME, PT, english


class ConvoyRadioTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = GAME / 'data/maps/Hoenn_MossdeepCity_SpaceCenter_1F/scripts.inc'
        cls.code = path.read_text(encoding='utf8')

    def test_ticket_has_priority(self):
        self.assertIn('goto_if_eq VAR_RESULT, TRUE, Meteor_Ready\n'
                      '\tgoto_if_eq VAR_HOENN_STORY, 16, Meteor_Convoy\n'
                      '\tgoto_if_lt VAR_HOENN_STORY, 17, Meteor_Wait\n', self.code)

    def test_both_answers_release_without_progress_changes(self):
        branch = self.code.split('Meteor_Convoy:\n', 1)[1].split('Meteor_Text_Choice::', 1)[0]
        self.assertEqual([line.strip() for line in branch.splitlines() if line.strip()], [
            'msgbox Meteor_Text_Choice, MSGBOX_YESNO',
            'goto_if_ne VAR_RESULT, YES, Meteor_Directions',
            'msgbox Meteor_Text_Convoy, MSGBOX_DEFAULT',
            'goto Meteor_End',
            'Meteor_Directions:',
            'msgbox Meteor_Text_Directions, MSGBOX_DEFAULT',
            'goto Meteor_End',
        ])
        self.assertIn('Meteor_End:\n\trelease\n\tend', self.code)

    def test_signal_and_destination_in_both_languages(self):
        en = english()
        for table, safe, reef in ((en, 'TWO', 'reef'), (PT, 'DOIS', 'recife')):
            self.assertIn(safe, table['Meteor_Text_Convoy'])
            self.assertIn(reef, table['Meteor_Text_Convoy'])
            for marker in ('SLATEPORT', '2F'):
                self.assertIn(marker, table['Meteor_Text_Directions'])
            self.assertTrue(table['Meteor_Text_Choice'])
