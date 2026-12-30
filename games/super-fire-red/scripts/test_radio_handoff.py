"""Check the Goldenrod epilogue handoffs from source, without an emulator."""
import json
from pathlib import Path
import re
import unittest


GAME = Path(__file__).resolve().parents[1]
MAPS = GAME / 'data/maps'
TOWER = 'Johto_GoldenrodCity_RadioTower_'


def script(name):
    return (MAPS / name / 'scripts.inc').read_text(encoding='utf-8')


class RadioHandoff(unittest.TestCase):
    def test_floor_one_after_registration(self):
        desk = script(TOWER + '1F')
        guide = desk.split('HarborClock_Guide:\n', 1)[1].strip()
        self.assertTrue(guide.startswith('goto_if_eq VAR_HOENN_STORY, 18, RadioDesk_Broadcast'))
        self.assertIn('RadioDesk_Broadcast:\n\tmsgbox ElmRadio_Text_Hint, MSGBOX_NPC', desk)
        self.assertIn('RadioDesk_CheckReports:\n\tgoto_if_lt VAR_HOENN_STORY, 18, HarborClock_Done', desk)

    def test_replay_destinations(self):
        dj = script(TOWER + '5F')
        self.assertIn('setvar VAR_HOENN_STORY, 19\nLeagueCast_Replay:', dj)
        replay = dj.split('LeagueCast_Replay:\n', 1)[1].split('LeagueCast_End:', 1)[0]
        hall = script('Hoenn_EverGrandeCity_HallOfFame')
        self.assertNotIn('setvar', replay)
        for state, target in enumerate(('NeedBirch', 'NeedElm', 'Both', 'After'), 1):
            op = 'ge' if state == 4 else 'eq'
            self.assertIn(f'goto_if_{op} VAR_REGIONAL_REPORTS, {state}, Homecoming_{target}', replay)
            self.assertIn(f'Homecoming_{target}::\n\tmsgbox Homecoming_Text_{target}, MSGBOX_DEFAULT\n\trelease\n\tend', hall)
        self.assertTrue(replay.strip().endswith('msgbox RadioDesk_Text_Labs, MSGBOX_DEFAULT'))

    def test_olivine_sailor_replays_dedication_without_changing_progress(self):
        city = script('Johto_OlivineCity')
        sailor = city.split('Johto_OlivineCity_EventScript_Object2::', 1)[1].split(
            'Johto_OlivineCity_EventScript_Sign0::', 1)[0].strip()
        self.assertTrue(sailor.startswith('goto_if_lt VAR_HOENN_STORY, 19, OlivineSailor_Beacon'))
        self.assertNotRegex(sailor, r'\b(setvar|addvar|setflag|clearflag|warp)\b')
        self.assertIn('OlivineSailor_Beacon:\n\tmsgbox Johto_OlivineCity_Text_Sailor1, MSGBOX_NPC', sailor)
        for state, label, text in [(3, 'Hall', 'Both'), (4, 'Keepers', 'Light'), (5, 'Crew', 'Sea')]:
            self.assertIn(f'goto_if_eq VAR_REGIONAL_REPORTS, {state}, OlivineSailor_{label}', sailor)
            self.assertIn(f'OlivineSailor_{label}:\n\tmsgbox Homecoming_Text_{text}, MSGBOX_NPC\n\tend', sailor)

    def test_portuguese_floor_directions(self):
        """Floor labels in regional dialogue must be readable in Portuguese."""
        folder = GAME / 'hack-data/localization'
        for name in ('region_pilot_ptbr.json', 'regional_events_ptbr.json'):
            translations = json.loads((folder/name).read_text(encoding='utf-8'))
            for source, text in translations.items():
                with self.subTest(file=name, source=source):
                    self.assertNotRegex(text, r'\b\d+F\b')
                    for number in re.findall(r'\b(\d+)F\b', source):
                        word = {'1':'térreo|primeiro', '2':'segundo', '3':'terceiro',
                                '4':'quarto', '5':'quinto', '6':'sexto'}[number]
                        self.assertRegex(text, rf'\b(?:{number}º|{word})\b')

    def test_portuguese_hints(self):
        translations = json.loads((GAME / 'hack-data/localization/region_pilot_ptbr.json').read_text(encoding='utf-8'))
        for name, labels in (
            ('Johto_NewBarkTown_Lab', ['ElmRadio_Text_Hint']),
            (TOWER + '1F', ['RadioDesk_Text_Labs']),
            ('Hoenn_EverGrandeCity_HallOfFame', ['Homecoming_Text_' + suffix for suffix in
                                                ('NeedBirch', 'NeedElm', 'Both', 'After', 'Light', 'Sea')]),
        ):
            source = script(name)
            for label in labels:
                match = re.search(label + r'::\s+\.string "([^"]+)\$"', source)
                self.assertIsNotNone(match, label)
                english = match[1].replace(r'\n', '\n')
                self.assertTrue(translations.get(english), label)


if __name__ == '__main__':
    unittest.main()
