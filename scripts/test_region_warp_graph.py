"""Check installed Johto/Hoenn warp IDs across all map groups, including shared layouts."""
import json
from pathlib import Path
import unittest


DATA = Path(__file__).resolve().parents[1] / 'games/super-fire-red/data'
PREFIXES = ('Johto_', 'Hoenn_')
# Two cavern shortcuts return to the entrance. The upstairs bedroom also
# inherits a same-room destination from the supplied New Bark map.
ASYMMETRIC = {
    ('Hoenn_SeafloorCavern_Room4', 10, 15, 'Hoenn_SeafloorCavern_Entrance', 0),
    ('Hoenn_SeafloorCavern_Room6', 14, 8, 'Hoenn_SeafloorCavern_Entrance', 0),
    ('Johto_NewBarkTown_PlayersHouse_2F', 1, 6, 'Johto_NewBarkTown_PlayersHouse_2F', 0),
}


def read(path):
    return json.loads((DATA / path).read_bytes())


class RegionWarps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        groups = read('maps/map_groups.json')
        cls.names = [name for group in groups['group_order'] for name in groups[group]
                     if name.startswith(PREFIXES)]
        cls.maps = {m['id']: m for name in cls.names
                    for m in [read(f'maps/{name}/map.json')]}
        cls.layouts = {row['id']: row for row in read('layouts/layouts.json')['layouts'] if 'id' in row}

    def test_registration(self):
        installed = {p.parent.name for p in (DATA/'maps').glob('*/map.json')
                     if p.parent.name.startswith(PREFIXES)}
        self.assertCountEqual(installed, self.names)
        self.assertEqual(len(self.maps), len(self.names))
        self.assertCountEqual((m['name'] for m in self.maps.values()), self.names)

    def test_destinations(self):
        exceptions = set()
        for source in self.maps.values():
            seen = set()
            layout = self.layouts[source['layout']]
            for i, warp in enumerate(source['warp_events']):
                with self.subTest(room=source['name'], slot=i):
                    x, y = warp['x'], warp['y']
                    self.assertTrue(0 <= x < layout['width'] and 0 <= y < layout['height'])
                    self.assertNotIn((x, y, warp['elevation']), seen)
                    seen.add((x, y, warp['elevation']))
                    dest = self.maps[warp['dest_map']]
                    slot = int(warp['dest_warp_id'])
                    self.assertTrue(0 <= slot < len(dest['warp_events']))
                    if dest['warp_events'][slot]['dest_map'] != source['id']:
                        exceptions.add((source['name'], x, y, dest['name'], slot))
        self.assertEqual(exceptions, ASYMMETRIC)


if __name__ == '__main__':
    unittest.main()
