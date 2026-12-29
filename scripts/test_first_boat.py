"""Check the first boat's return without overriding the regional bulletin."""
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


class FirstBoat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = GAME / 'data/maps/Johto_OlivineCity_Lighthouse_1F/scripts.inc'
        cls.relay, cls.default = script.read_text(encoding='utf8').split('LightEcho_Default:\n')

    def test_relay_has_priority(self):
        self.assertIn('goto_if_ne VAR_SLATEPORT_BULLETIN, 6, LightEcho_Default\n'
                      '\tgoto_if_ne VAR_0x40F8, 3, LightEcho_Default', self.relay)
        self.assertTrue(self.default.startswith(
            '\tgoto_if_eq VAR_0x40F8, 3, FirstBoat_Offer\n'
            '\tmsgbox Johto_OlivineCity_Lighthouse_1F_Text_Hint, MSGBOX_NPC\n\tend'))

    def test_choices_are_replayable(self):
        self.assertIn('msgbox FirstBoat_Text_Offer, MSGBOX_YESNO\n'
                      '\tgoto_if_ne VAR_RESULT, YES, FirstBoat_Pier\n'
                      '\tmsgbox FirstBoat_Text_Note, MSGBOX_DEFAULT\n\tgoto LightEcho_End\n'
                      'FirstBoat_Pier:\n\tmsgbox FirstBoat_Text_Pier, MSGBOX_DEFAULT\n'
                      '\tgoto LightEcho_End', self.default)
        self.assertIn('LightEcho_End::\n\trelease\n\tend', self.relay)
        self.assertNotRegex(self.default, r'\b(setvar|addvar|setflag|clearflag|giveitem|warp)\b')

    def test_bilingual_pages(self):
        texts = english()
        for label in ('FirstBoat_Text_Offer', 'FirstBoat_Text_Note', 'FirstBoat_Text_Pier'):
            for text in (texts[label], PT[label]):
                self.assertEqual(text.count(r'\p'), 1)


if __name__ == '__main__':
    unittest.main()
