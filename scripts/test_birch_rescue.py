"""Run the Route 101 event branches with stubbed engine responses, without a ROM."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot_story

DATA = Path(__file__).resolve().parents[1] / 'games/super-fire-red/data'
ROUTE = DATA / 'maps/Hoenn_Route101'
SCRIPT = (ROUTE / 'scripts.inc').read_text(encoding='utf8')
LINES = [s.strip() for s in SCRIPT.splitlines() if s.strip()]
PREFIX = 'Hoenn_Route101_EventScript_'
NO_ROOM = 'EventScript_NoMoreRoomForPokemon'


def run(state, entry='Object2', *, full=False, delivery='0', outcome='WON', choice=0):
    """Follow control flow in the actual script, recording observable side effects."""
    effects = []
    cursor = LINES.index(PREFIX + entry + '::') + 1
    for _ in range(150):
        line = LINES[cursor]
        cursor += 1
        op, _, args = line.partition(' ')
        parts = args.split(', ')
        if op == 'end':
            return effects
        if op == 'specialvar':
            state[parts[0]] = {'IsPlayerPartyAndPokemonStorageFull': 'TRUE' if full else 'FALSE',
                               'GetBattleOutcome': 'B_OUTCOME_' + outcome}[parts[1]]
        elif op == 'msgbox' and parts[-1] == 'MSGBOX_YESNO':
            state['VAR_RESULT'] = 'YES' if choice == 0 else 'NO'
            choice -= 1
        elif op == 'givemon':
            effects.append(op)
            state['VAR_RESULT'] = delivery
        elif op == 'setvar':
            state[parts[0]] = parts[1]
        elif op in ('goto', 'goto_if_eq', 'goto_if_ne', 'goto_if_ge'):
            if op != 'goto':
                value, expected = state[parts[0]], parts[1]
                if not {'goto_if_eq': value == expected, 'goto_if_ne': value != expected,
                        'goto_if_ge': value >= expected}[op]:
                    continue
            if parts[-1] == NO_ROOM:
                return effects + [NO_ROOM]
            cursor = LINES.index(parts[-1] + '::') + 1
        elif op in ('release', 'releaseall', 'dowildbattle', 'applymovement', 'setflag', 'special'):
            effects.append(line)
    raise AssertionError('Script did not terminate')


class BirchTests(unittest.TestCase):
    def test_generator_matches_installed_scripts(self):
        name = 'Hoenn_Route101'
        text = lambda label: 'Hoenn_' + label
        bag = pilot_story.object_script('Route101', 2, name, text, lambda i: i + 1)
        _, extra, coords = pilot_story.map_extras('Route101', name, text, lambda *_: None)
        self.assertIn(bag, SCRIPT)
        self.assertIn(extra[1], SCRIPT)
        self.assertEqual(coords, json.loads((ROUTE / 'map.json').read_bytes())['coord_events'])
        self.assertIn('def_special IsPlayerPartyAndPokemonStorageFull', (DATA / 'specials.inc').read_text())

    def test_full_storage_allows_retreat_and_return(self):
        state = {'VAR_HOENN_STORY': '1'}
        self.assertEqual(run(state, full=True), [NO_ROOM])
        self.assertEqual(run(dict(state), 'PreventExitSouth', full=True), ['releaseall'])
        self.assertEqual(state['VAR_HOENN_STORY'], '1')
        self.assertTrue(run(state, 'PreventExitSouth')[0].startswith('applymovement '))
        self.assertEqual(run(state, delivery='1').count('givemon'), 1)
        self.assertEqual(state['VAR_HOENN_STORY'], '3')

    def test_delivery_failure_does_not_commit_choice(self):
        state = {'VAR_HOENN_STORY': '1'}
        self.assertEqual(run(state, delivery='2', choice=2), ['givemon', NO_ROOM])
        self.assertNotIn('VAR_HOENN_STARTER', state)
        self.assertEqual(state['VAR_HOENN_STORY'], '1')

    def test_outcome_retry_and_no_duplicate(self):
        for choice in range(3):
            for failure in ('RAN', 'PLAYER_TELEPORTED', 'LOST', 'DRAW', 'MON_FLED'):
                for success in ('WON', 'CAUGHT'):
                    with self.subTest(choice=choice, failure=failure, success=success):
                        state = {'VAR_HOENN_STORY': '1'}
                        self.assertEqual(run(state, choice=choice, outcome=failure),
                                         ['givemon', 'dowildbattle', 'release'])
                        self.assertEqual(state['VAR_HOENN_STORY'], '2')
                        self.assertEqual(state['VAR_HOENN_STARTER'], str(choice))
                        retry = run(state, full=True, outcome=success)
                        self.assertNotIn('givemon', retry)
                        self.assertIn('dowildbattle', retry)
                        self.assertIn('setflag FLAG_HIDE_HOENN_ROUTE101_RESCUE', retry)
                        self.assertIn('special HealPlayerParty', retry)
                        self.assertEqual(state['VAR_HOENN_STORY'], '3')
                        self.assertEqual(run(state), ['release'])


if __name__ == '__main__':
    unittest.main()
