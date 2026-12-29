"""Check collision connectivity around field notes, including every Cliff Edge entrance."""
from pathlib import Path
import json
import struct
import unittest

GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
MAPS = GAME / 'data/maps'
LAYOUTS = {row['id']: row for row in json.loads((GAME / 'data/layouts/layouts.json').read_bytes())['layouts'] if 'id' in row}
SITES = """Hoenn_AlteringCave
Hoenn_EverGrandeCity_Hall1
Hoenn_EverGrandeCity_Hall2
Hoenn_EverGrandeCity_Hall3
Hoenn_EverGrandeCity_Hall4
Hoenn_EverGrandeCity_Hall5
Hoenn_EverGrandeCity_PokemonLeague_1F
Hoenn_GraniteCave_StevensRoom
Hoenn_LavaridgeTown_Gym_B1F
Hoenn_MagmaHideout_3F_2R
Hoenn_ScorchedSlab
Hoenn_SeafloorCavern_Room8
Hoenn_SootopolisCity_Gym_B1F
Johto_CliffEdgeCave
Johto_DragonsDen_Cavern
Johto_Gate_RuinsOfAlph_Route32
Johto_Gate_RuinsOfAlph_Route36
Johto_GoldenrodCity_RadioTower_4F
Johto_MtSilver_1F_ItemRoom
Johto_MtSilver_1F_MoltresRoom
Johto_RocketHideout_B2F
Johto_RuinsOfAlph_B1F
Johto_RuinsOfAlph_Lab
Johto_RuinsOfAlph_WordsRoom1
Johto_RuinsOfAlph_WordsRoom2
Johto_RuinsOfAlph_WordsRoom3
Johto_RuinsOfAlph_WordsRoom4
Johto_SafariZoneGate_SafariZoneEntrance
Johto_SlowpokeWell_B2F
Johto_TrainerHill_Entrance
Johto_UnionCave_B2F""".split()


def neighbors(p):
    x, y = p
    return {(x-1,y), (x+1,y), (x,y-1), (x,y+1)}


def reachable(start, cells):
    visited = {start}
    todo = [start]
    while todo:
        for p in (neighbors(todo.pop()) & cells) - visited:
            visited.add(p)
            todo.append(p)
    return visited


class InteriorTests(unittest.TestCase):
    def test_regional_coverage(self):
        totals = {}
        for path in MAPS.glob('*/map.json'):
            region = path.parent.name.split('_')[0]
            if region not in ('Hoenn', 'Johto'):
                continue
            data = json.loads(path.read_bytes())
            kind = data['map_type']
            if kind not in ('MAP_TYPE_INDOOR', 'MAP_TYPE_UNDERGROUND'):
                continue
            totals[region, kind] = totals.get((region, kind), 0) + 1
            if any(data[key] for key in ('object_events', 'coord_events', 'bg_events')):
                continue
            self.assertEqual(kind, 'MAP_TYPE_UNDERGROUND', path)
            exits = len(data['warp_events']) + len(data['connections'] or [])
            self.assertGreaterEqual(exits, 2, path)
        for region, indoor, underground in [('Johto', 149, 53), ('Hoenn', 196, 75)]:
            self.assertGreaterEqual(totals[region, 'MAP_TYPE_INDOOR'], indoor)
            self.assertGreaterEqual(totals[region, 'MAP_TYPE_UNDERGROUND'], underground)

    def test_no_lost_paths(self):
        self.assertEqual(len(set(SITES)), 31)
        for name in SITES:
            with self.subTest(name=name):
                folder = MAPS / name
                data = json.loads((folder / 'map.json').read_bytes())
                layout = LAYOUTS[data['layout']]
                w = layout['width']
                tiles = struct.iter_unpack('<H', (GAME / layout['blockdata_filepath']).read_bytes())
                cells = {(i % w, i // w) for i, (tile,) in enumerate(tiles) if not tile & 0xc00}
                warps = {(e['x'], e['y']) for e in data['warp_events']}
                # Alph uses scripted falls rather than warp events.
                if name.startswith('Johto_RuinsOfAlph_WordsRoom'):
                    landing = [(10, 6), (9, 5), (10, 6), (5, 2)][int(name[-1]) - 1]
                    warps.add(landing)
                    for event in data['coord_events']:
                        point = (event['x'], event['y'])
                        self.assertIn(point, reachable(landing, cells))
                        warps.add(point)
                objects = {(e['x'], e['y']) for e in data['object_events']}
                self.assertTrue(objects)
                self.assertEqual(len(objects), len(data['object_events']))
                self.assertFalse(objects & warps)
                self.assertTrue(objects <= cells)
                floor = cells - objects
                approaches = set()
                for start in warps:
                    after = reachable(start, floor)
                    self.assertEqual(reachable(start, cells) - objects, after)
                    approaches |= after - warps
                for point in objects:
                    self.assertTrue(neighbors(point) & approaches, point)
                scripts = (folder / 'scripts.inc').read_text(encoding='utf8')
                for obj in data['object_events']:
                    self.assertIn(obj['script'] + '::', scripts)


if __name__ == '__main__':
    unittest.main()
