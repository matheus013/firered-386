"""Keep authored quest scripts when reinstalling the Johto houses."""
import tempfile
import unittest
from pathlib import Path

if __package__:
    from .install_johto_houses import HOMES, QUEST_HOMES, dialogue, install_dialogue
else:
    from install_johto_houses import HOMES, QUEST_HOMES, dialogue, install_dialogue


class HouseDialogueTest(unittest.TestCase):
    def test_quest_bootstrap_and_reinstall(self):
        maps = Path(__file__).resolve().parents[1] / 'games/super-fire-red/data/maps'
        checked = set()
        with tempfile.TemporaryDirectory() as folder:
            for town, _, _, suffix, _, _, tip, note in HOMES:
                name = f'Johto_{town}_{suffix}'
                if name not in QUEST_HOMES:
                    continue
                checked.add(name)
                target = Path(folder) / name
                expected = (maps / name / 'scripts.inc').read_bytes()
                for state in (None, dialogue(name, tip, note).encode(), expected):
                    if state is not None:
                        target.write_bytes(state)
                    install_dialogue(target, name, tip, note)
                    self.assertEqual(target.read_bytes(), expected)
                target.write_bytes(b'@ local event')
                install_dialogue(target, name, tip, note)
                self.assertEqual(target.read_bytes(), b'@ local event')
        self.assertEqual(checked, QUEST_HOMES)


if __name__ == '__main__':
    unittest.main()
