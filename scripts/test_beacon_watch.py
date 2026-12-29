"""Check the Olivine watch guide and preserve the bulletin relay."""
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


class BeaconWatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = GAME / 'data/maps/Johto_OlivineCity_Lighthouse_2F/scripts.inc'
        cls.guide, cls.hint = path.read_text(encoding='utf8').split('LightEcho_Hint:\n')

    def test_relay_priority_and_default(self):
        self.assertIn('goto_if_lt VAR_OLIVINE_BULLETIN, 1, LightEcho_Hint\n'
                      '\tgoto_if_gt VAR_OLIVINE_BULLETIN, 2, LightEcho_Hint', self.guide)
        self.assertIn('setvar VAR_OLIVINE_BULLETIN, 2\n\tgoto LightEcho_End', self.guide)
        self.assertTrue(self.hint.startswith(
            '\tgoto_if_eq VAR_0x40F8, 1, BeaconWatch_Offer\n'
            '\tgoto_if_eq VAR_0x40F8, 2, BeaconWatch_Offer\n'
            '\tmsgbox Johto_OlivineCity_Lighthouse_2F_Text_Hint, MSGBOX_NPC'))

    def test_read_only_choices(self):
        self.assertIn('msgbox BeaconWatch_Text_Offer, MSGBOX_YESNO\n'
                      '\tgoto_if_ne VAR_RESULT, YES, BeaconWatch_Signal\n'
                      '\tgoto_if_eq VAR_0x40F8, 2, BeaconWatch_Return\n'
                      '\tmsgbox BeaconWatch_Text_Herbs, MSGBOX_DEFAULT\n\tgoto BeaconWatch_End', self.hint)
        self.assertIn('BeaconWatch_Return:\n\tmsgbox BeaconWatch_Text_Return, MSGBOX_DEFAULT\n'
                      '\tgoto BeaconWatch_End', self.hint)
        self.assertIn('BeaconWatch_Signal:\n\tmsgbox BeaconWatch_Text_Signal, MSGBOX_DEFAULT\n'
                      'BeaconWatch_End:\n\trelease\n\tend', self.hint)
        self.assertNotRegex(self.hint, r'\b(setvar|addvar|setflag|clearflag|giveitem|warp)\b')

    def test_bilingual_pages(self):
        source = english()
        for key in ('Offer', 'Herbs', 'Return', 'Signal'):
            label = 'BeaconWatch_Text_' + key
            for translation in (source[label], PT[label]):
                self.assertEqual(translation.count(r'\p'), 1)


if __name__ == '__main__':
    unittest.main()
