"""Static checks for the Magma shipment log and Mew diary rewards."""
from pathlib import Path
import unittest


MAPS = Path(__file__).resolve().parents[1] / 'data/maps'


def read(name):
    text = (MAPS / name / 'scripts.inc').read_text(encoding='utf-8')
    return '\n'.join(line.strip() for line in text.splitlines()
                     if line.strip() and not line.lstrip().startswith('@'))


MAGMA = read('Hoenn_MagmaHideout_1F')
HARBOR = read('Hoenn_SlateportCity_Harbor')


class RegionalKeepsakes(unittest.TestCase):
    def test_bag_pc_and_full_pocket(self):
        for source, item, start, end, unlock in [
            (MAGMA, 'ITEM_MAGMA_EMBLEM', 'Magma_LogEmblem', 'Magma_LogEnd', 'release'),
            (HARBOR, 'ITEM_OLD_SEA_MAP', 'Faraway_DiaryMap', 'Faraway_DiaryEnd', 'releaseall'),
        ]:
            with self.subTest(item=item):
                self.assertEqual(source.count('giveitem ' + item), 1)
                self.assertIn('\n'.join([
                    start + ':',
                    'checkitem ' + item,
                    'goto_if_eq VAR_RESULT, TRUE, ' + end,
                    'checkpcitem ' + item,
                    'goto_if_eq VAR_RESULT, TRUE, ' + end,
                    'giveitem ' + item,
                    'call_if_eq VAR_RESULT, FALSE, EventScript_BagIsFullRet',
                    end + ':', unlock, 'end'
                ]), source)

    def test_log_advances_before_reward_and_can_be_revisited(self):
        self.assertIn('goto_if_lt VAR_HOENN_STORY, 11, Magma_LogWait\n'
                      'goto_if_ge VAR_HOENN_STORY, 12, Magma_LogDone\n'
                      'setvar VAR_HOENN_STORY, 12\nplayse SE_DING_DONG\n'
                      'msgbox Magma_Text_LogFound, MSGBOX_DEFAULT\ngoto Magma_LogEmblem', MAGMA)
        self.assertIn('Magma_LogDone::\n'
                      'goto_if_gt VAR_HOENN_STORY, 13, Magma_LogReturned\n'
                      'goto_if_eq VAR_HOENN_STORY, 13, Magma_LogValve\n'
                      'msgbox Magma_Text_LogDone, MSGBOX_DEFAULT\n'
                      'Magma_LogEmblem:', MAGMA)
        for stage in ('Valve', 'Returned'):
            self.assertIn(f'Magma_Log{stage}::\nmsgbox Magma_Text_{stage}, MSGBOX_DEFAULT\n'
                          'goto Magma_LogEmblem', MAGMA)

    def test_diary_preserves_mew_and_ferry(self):
        self.assertIn('PokemonMansion_3F_EventScript_DiaryFeb6th::\n'
                      'goto_if_unset FLAG_SYS_GAME_CLEAR, Mansion_ReadDiary\n'
                      'goto Faraway_Diary', read('PokemonMansion_3F'))
        self.assertIn('goto_if_ne VAR_0x406D, 0, Faraway_DiaryMap\n'
                      'setvar VAR_0x406D, 1\nmsgbox Faraway_Text_Chart, MSGBOX_DEFAULT\n'
                      'Faraway_DiaryMap:', HARBOR)
        ferry = HARBOR.split('Faraway_Board::')[1]
        self.assertIn('goto_if_eq VAR_0x406D, 0, Faraway_Closed', ferry)
        self.assertNotIn('ITEM_OLD_SEA_MAP', ferry)
        self.assertNotIn('ITEM_OLD_SEA_MAP', read('Hoenn_FarawayIsland_Interior'))


if __name__ == '__main__':
    unittest.main()
