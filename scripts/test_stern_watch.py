"""Validate Slateport's optional harbor hints without running a full campaign."""
import json
import re
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


class SternWatchTest(unittest.TestCase):
    def test_hints(self):
        script = (GAME / 'data/maps/Hoenn_SlateportCity/scripts.inc').read_text(encoding='utf8')
        section = script.split('Hoenn_SlateportCity_EventScript_Object1::')[1].split(
            'Hoenn_SlateportCity_EventScript_Object2::')[0]
        hints = {5: 'Engineer', 6: 'Radio', 7: 'Scouts', 8: 'Scouts',
                 16: 'Convoy', 17: 'League', 18: 'Tower'}
        self.assertEqual(re.findall(r'goto_if_eq VAR_HOENN_STORY, (\d+), SternWatch_(\w+)', section),
                         [(str(k), v) for k, v in hints.items()])
        self.assertIn('msgbox Hoenn_SlateportCity_Text_EveryoneCallsHimCaptStern, MSGBOX_NPC\n\tend', section)
        self.assertNotRegex(section, r'(?m)^\s*(setvar|setflag|additem|trainerbattle)\b')
        localized = json.loads((GAME / 'hack-data/localization/region_pilot_ptbr.json').read_text(encoding='utf8'))
        texts = english()
        for name in set(hints.values()):
            label = 'SternWatch_Text_' + name
            self.assertIn(f'SternWatch_{name}:\n\tmsgbox {label}, MSGBOX_NPC\n\tend', section)
            self.assertEqual(localized[texts[label]], PT[label])


if __name__ == '__main__':
    unittest.main()
