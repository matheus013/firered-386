"""Targeted checks for the optional Violet school radio segment."""
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


class VioletBroadcastTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = (GAME / 'data/maps/Johto_VioletCity/scripts.inc').read_text(encoding='utf8')
        boy = script.split('Johto_VioletCity_EventScript_Object1::')[1].split('VioletRadio_Academy:')[0]
        cls.commands = [s.strip() for s in boy.splitlines() if s.strip() and not s.strip().startswith('@')]

    def test_gates(self):
        self.assertEqual(self.commands[:7], [
            'goto_if_lt VAR_JOHTO_STORY, 3, VioletRadio_Academy',
            'goto_if_eq VAR_0x402D, 0, VioletRadio_Static',
            'goto_if_eq VAR_0x402D, 1, VioletRadio_Frequency',
            'goto_if_eq VAR_0x402D, 2, VioletRadio_Studio',
            'goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, VioletRadio_Distress',
            'goto_if_eq VAR_0x402E, 0, VioletRadio_Lake',
            'goto_if_questlog EventScript_ReleaseEnd',
        ])

    def test_reward(self):
        self.assertEqual(self.commands[7:], [
            'lock', 'faceplayer',
            'goto_if_set FLAG_UNUSED_0x4AF, VioletRadio_Replay',
            'msgbox VioletRadio_Text_Interview, MSGBOX_YESNO',
            'goto_if_eq VAR_RESULT, NO, VioletRadio_End',
            'giveitem ITEM_DIVE_BALL, 3',
            'goto_if_eq VAR_RESULT, FALSE, VioletRadio_Full',
            'setflag FLAG_UNUSED_0x4AF',
            'msgbox VioletRadio_Text_OnAir, MSGBOX_DEFAULT',
            'VioletRadio_End:', 'release', 'end',
            'VioletRadio_Replay:', 'msgbox VioletRadio_Text_Replay, MSGBOX_DEFAULT',
            'goto VioletRadio_End',
            'VioletRadio_Full:', 'msgbox VioletRadio_Text_Full, MSGBOX_DEFAULT',
            'goto VioletRadio_End',
        ])

    def test_bilingual(self):
        texts = english()
        for part in ('Interview', 'Full', 'OnAir', 'Replay'):
            label = 'VioletRadio_Text_' + part
            self.assertTrue(texts[label] and PT[label])

    def test_fisherman_only_invites_when_the_school_is_ready(self):
        script = (GAME / 'data/maps/Johto_LakeOfRage/scripts.inc').read_text(encoding='utf8')
        self.assertIn('goto_if_eq VAR_0x402E, 1, LakeRage_Calm', script)
        calm = script.split('LakeRage_Calm::')[1].split('LakeRage_Text_Invitation::')[0]
        self.assertEqual([line.strip() for line in calm.splitlines() if line.strip()], [
            'goto_if_set FLAG_UNUSED_0x4AF, LakeRage_Recording',
            'goto_if_lt VAR_JOHTO_STORY, 3, LakeRage_Fishing',
            'goto_if_lt VAR_0x402D, 3, LakeRage_Fishing',
            'goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, LakeRage_Fishing',
            'msgbox LakeRage_Text_Invitation, MSGBOX_NPC', 'end',
            'LakeRage_Fishing:', 'msgbox Johto_LakeOfRage_Text_GrampsCleared, MSGBOX_NPC', 'end',
            'LakeRage_Recording:', 'msgbox LakeRage_Text_Recording, MSGBOX_NPC', 'end',
        ])
        texts = english()
        for label in ('LakeRage_Text_Invitation', 'LakeRage_Text_Recording'):
            self.assertIn('VIOLET', texts[label])
            self.assertIn('VIOLET', PT[label])


if __name__ == '__main__':
    unittest.main()
