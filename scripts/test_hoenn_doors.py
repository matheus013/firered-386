"""Ensure the secondary Hoenn group can be reattached without moving any exterior door."""
if __package__:
    from .region_groups import group_family
else:
    from region_groups import group_family
import json
from pathlib import Path
import unittest

if __package__:
    from .hoenn_doors import preserve_interior_warps
else:
    from hoenn_doors import preserve_interior_warps

MAPS = Path(__file__).resolve().parents[1]/'games/super-fire-red/data/maps'


class InteriorDoors(unittest.TestCase):
    def test_preserved_slots(self):
        groups = json.loads((MAPS/'map_groups.json').read_text())
        self.assertEqual(groups['group_order'][45], 'gMapGroup_HoennInteriors')
        interiors = {json.loads((MAPS/name/'map.json').read_text())['id']
                     for key in group_family(groups, 'gMapGroup_HoennInteriors') for name in groups[key]}
        doors = 0
        for town in (m for key in group_family(groups, 'gMapGroup_Hoenn') for m in groups[key]):
            original = json.loads((MAPS/town/'map.json').read_text())
            exits = original['warp_events']
            # The rear spring entrance also follows the original batch doors.
            extra = [w for w in exits if w['dest_map'] in interiors or
                     (town == 'Hoenn_LavaridgeTown' and (w['x'], w['y']) == (9, 2))]
            base = [w for w in exits if w not in extra]
            closed = [w['dest_map'].replace('MAP_HOENN_', 'MAP_', 1) for w in extra]
            if not closed:
                continue
            doors += len(closed)
            with self.subTest(town=town):
                self.assertEqual(len(exits), len({(w['x'], w['y']) for w in exits}))
                with self.assertRaises(ValueError):
                    preserve_interior_warps(original, groups, base + [{}], closed[:])
                preserve_interior_warps(original, groups, base, closed)
                self.assertEqual(exits, base)
                self.assertFalse(closed)
        self.assertGreaterEqual(doors, 55)


if __name__ == '__main__':
    unittest.main()
