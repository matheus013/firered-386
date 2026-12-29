"""Check the optional Slateport dedication independently of a campaign."""
import json
import unittest

if __package__:
    from .region_pilot_ptbr import GAME, PT, english
else:
    from region_pilot_ptbr import GAME, PT, english


def interaction(area, event, story, signed=False, answer='NO', replay=False):
    folder = GAME / 'data/maps' / area
    assert event in {e['script'] for key in ('bg_events', 'object_events')
                     for e in json.loads((folder / 'map.json').read_text(encoding='utf8'))[key]}
    code = [s.strip() for s in (folder / 'scripts.inc').read_text(encoding='utf8').splitlines()]
    pc = code.index(event + '::') + 1
    messages = []
    locked = False
    for _ in range(30):
        line = code[pc]
        pc += 1
        if not line or line.startswith('@') or line.endswith(':'):
            continue
        op, *args = line.replace(',', '').split()
        if op == 'end':
            assert not locked
            return messages, signed
        if op == 'msgbox':
            messages.append(args[0])
        elif op in ('lockall', 'releaseall', 'lock', 'release'):
            locked = op in ('lockall', 'lock')
        elif op == 'faceplayer':
            assert locked
        elif op == 'setflag':
            assert args == ['FLAG_0x145'] and not signed and locked
            signed = True
        elif op == 'goto_if_questlog':
            if replay:
                return messages, signed
        elif op.startswith('goto_if_'):
            condition = {
                ('goto_if_lt', 'VAR_HOENN_STORY', '17'): story < 17,
                ('goto_if_eq', 'VAR_HOENN_STORY', '5'): story == 5,
                ('goto_if_eq', 'VAR_HOENN_STORY', '6'): story == 6,
                ('goto_if_ne', 'VAR_RESULT', 'YES'): answer != 'YES',
                ('goto_if_set', 'FLAG_0x145'): signed,
            }[(op, *args[:-1])]
            if condition:
                pc = code.index(args[-1] + ':') + 1
        else:
            raise AssertionError(line)
    raise AssertionError('Unexpected loop in plaque event')


class ReefPlaqueTest(unittest.TestCase):
    def test_shipyard_drill(self):
        area = 'Hoenn_SlateportCity_SternsShipyard_1F'
        engineer = (area, area + '_Engineer')
        model = [area + '_Text_Engineer']
        self.assertEqual(interaction(*engineer, 16, True), (model, True))
        self.assertEqual(interaction(*engineer, 17), (model, False))
        self.assertEqual(interaction(*engineer, 17, True, replay=True), ([], True))
        texts = english()
        for answer, result in [('YES', 'Clear'), ('NO', 'Caution'), ('B', 'Caution')]:
            expected = ['ReefDrill_Text_Question', 'ReefDrill_Text_' + result]
            for stage in (17, 18, 19):
                self.assertEqual(interaction(*engineer, stage, True, answer), (expected, True))
            for label in expected:
                self.assertTrue(PT[label] and texts[label])

    def test_optional_signature(self):
        city = 'Hoenn_SlateportCity'
        exhibit = city + '_OceanicMuseum_1F'
        sign = (exhibit, exhibit + '_WhirlpoolExperiment')
        family = (city, city + '_EventScript_Object3')
        old = sign[1] + '_Text'
        self.assertEqual(interaction(*sign, 16, answer='YES'), ([old], False))
        self.assertEqual(interaction(*sign, 17, replay=True), ([], False))
        for stage in (17, 18, 19):
            self.assertEqual(interaction(*family, stage), (['ReefPlaque_Text_Invite'], False))
            offer = 'ReefPlaque_Text_Offer'
            plaque = 'ReefPlaque_Text_Signed'
            self.assertEqual(interaction(*sign, stage), ([offer, old], False))
            self.assertEqual(interaction(*sign, stage, answer='YES'), ([offer, plaque], True))
            self.assertEqual(interaction(*sign, stage, True), ([plaque], True))
            self.assertEqual(interaction(*family, stage, True), (['ReefPlaque_Text_Family'], True))

    def test_localization(self):
        texts = english()
        for suffix in ('Offer', 'Signed', 'Family', 'Invite'):
            key = 'ReefPlaque_Text_' + suffix
            self.assertTrue(texts[key] and PT[key])
            self.assertEqual(texts[key].count('{PLAYER}'), PT[key].count('{PLAYER}'))
