"""Resolve the 91 reference entries to registered G World destinations."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'games/super-fire-red'
MAPS = GAME / 'data/maps'

# Cabins are numbered by deck in G World. Their reference compass names
# track coverage of separate rooms, not a reproduction of the ship plan.
ALIASES = {
    'NationalPark_Normal': 'Johto_NationalPark',
    'NationalPark_BugContest': 'Johto_NationalPark',
    'OlivineCity_PortOutside': 'Johto_SSAqua_Exterior',
    'SSAqua_1F': 'Johto_SSAqua_1F_Corridor',
    'SSAqua_B1F': 'Johto_SSAqua_B1F_Corridor',
    'SSAqua_CaptainsRoom': 'Johto_SSAqua_CaptainsOffice',
    'SSAqua_PlayersRoom': 'Johto_SSAqua_1F_Room1',
    'BattleFrontier_BattleTowerLobby': 'Johto_EcruteakCity_BattleTowerLobby',
    'LakeOfRageLowTide': 'Johto_LakeOfRage',
    'MtSilver_SummitDay': 'Johto_MtSilver_Summit',
    'MtSilver_SummitNight': 'Johto_MtSilver_Summit',
    'Route22': 'Route22',
    'VictoryRoadKanto_B2F': 'VictoryRoad_2F',
}
for i, direction in enumerate('NE NNE NW SE SSE SSW SW'.split()):
    deck = '2F' if i < 3 else 'B1F'
    room = i + 1 if i < 3 else i - 2
    ALIASES['SSAqua_Room' + direction] = f'Johto_SSAqua_{deck}_Room{room}'


class Catalog(unittest.TestCase):
    def test_registered_destinations(self):
        doc = (ROOT / 'docs/GEOGRAPHY_GITHUB.md').read_text(encoding='utf8')
        names = re.findall(r'^\| \[([^]]+)\]', doc, re.M)
        self.assertEqual(len(set(names)), 91)
        groups = json.loads((MAPS / 'map_groups.json').read_bytes())
        active = {name for key in groups['group_order'] for name in groups[key]}
        layouts = {a.get('id'): a for a in json.loads(
            (GAME / 'data/layouts/layouts.json').read_bytes())['layouts']}
        for name in names:
            with self.subTest(name=name):
                target = ALIASES.get(name)
                if not target:
                    targets = active & {'Hoenn_' + name, 'Johto_' + name}
                    self.assertEqual(len(targets), 1)
                    target, = targets
                self.assertIn(target, active)
                area = json.loads((MAPS / target / 'map.json').read_bytes())
                layout = layouts[area['layout']]
                self.assertEqual((GAME / layout['blockdata_filepath']).stat().st_size,
                                 layout['width'] * layout['height'] * 2)

    def test_shared_variants(self):
        for name, markers in {
            'Johto_NationalPark': ('Park_Judge', 'Park_Battle'),
            'Johto_LakeOfRage': ('setmaplayoutindex LAYOUT_JOHTO_LAKE_OF_RAGE_LOW_TIDE',),
            'Johto_MtSilver_Summit': ('Silver_Dawn', 'Silver_Text_Dusk'),
            'Johto_ReceptionGate': ('warp MAP_VICTORY_ROAD_2F', 'warp MAP_ROUTE22_NORTH_ENTRANCE'),
        }.items():
            script = (MAPS / name / 'scripts.inc').read_text(encoding='utf8')
            for marker in markers:
                self.assertIn(marker, script)


if __name__ == '__main__':
    unittest.main()
