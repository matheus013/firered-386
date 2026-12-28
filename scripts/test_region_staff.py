"""Check coach coverage, event IDs and staff regeneration in Johto and Hoenn."""
import json
from pathlib import Path
import re
import unittest

if __package__:
    from .region_staff import staff_for_interior
else:
    from region_staff import staff_for_interior

GAME = Path(__file__).resolve().parents[1]/'games/super-fire-red'


class StaffTest(unittest.TestCase):
    def test_registered_centers(self):
        registry = (GAME/'src/data/training_centers.h').read_text()
        for region, count in [('Johto', 10), ('Hoenn', 15)]:
            centers = set(re.findall(r'MAP_'+region.upper()+r'_\w+_POKEMON_CENTER_1F', registry))
            self.assertEqual(len(centers), count)
            for p in sorted((GAME/'data/maps').glob(region+'_*_PokemonCenter_1F/map.json')):
                d = json.loads(p.read_bytes())
                with self.subTest(map=d['id']):
                    centers.remove(d['id'])
                    nurse = ('OBJ_EVENT_GFX_NURSE', 7, 2, d['name']+'_EventScript_Nurse')
                    staff = d['object_events']
                    self.assertEqual(staff[:2], staff_for_interior(d['layout'], nurse))
                    self.assertEqual(staff[0]['graphics_id'], 'OBJ_EVENT_GFX_NURSE')
                    self.assertEqual(staff[1]['script'], 'EventScript_TrainingCoach')
                    self.assertEqual(sum(o['script']=='EventScript_TrainingCoach' for o in staff), 1)
                    self.assertFalse(any((o['x'],o['y']) in [(10,6),(10,7)]
                                         for o in staff[2:]+d['warp_events']))
            self.assertFalse(centers)

    def test_mart_has_no_coach(self):
        self.assertEqual(len(staff_for_interior('LAYOUT_MART', ('OBJ_EVENT_GFX_CLERK',2,3,'Clerk'))), 1)


if __name__ == '__main__':
    unittest.main()
