"""Check installed Johto/Hoenn warp IDs across all map groups, including shared layouts."""
import json
import re
import struct
from pathlib import Path
import unittest

if __package__:
    from .test_johto_connectivity import attributes
else:
    from test_johto_connectivity import attributes


DATA = Path(__file__).resolve().parents[1] / 'games/super-fire-red/data'
PREFIXES = ('Johto_', 'Hoenn_')
# Two cavern shortcuts return to the entrance. The upstairs bedroom also
# inherits a same-room destination from the supplied New Bark map.
ASYMMETRIC = {
    # The Aqua dock pad is a one-way shortcut back to the entrance maze.
    ('Hoenn_AquaHideout_B2F', 32, 20, 'Hoenn_AquaHideout_B1F', 4),
    ('Hoenn_SeafloorCavern_Room4', 10, 15, 'Hoenn_SeafloorCavern_Entrance', 0),
    ('Hoenn_SeafloorCavern_Room6', 14, 8, 'Hoenn_SeafloorCavern_Entrance', 0),
    ('Johto_NewBarkTown_PlayersHouse_2F', 1, 6, 'Johto_NewBarkTown_PlayersHouse_2F', 0),
}


def read(path):
    return json.loads((DATA / path).read_bytes())


def check_slot_count(label, entries):
    # WarpData stores mapGroup, mapNum and warpId as s8. Negative IDs are
    # reserved, so a group can use IDs 0 through 127, inclusive.
    if len(entries) > 128:
        raise ValueError(f'{label}: ID {len(entries)-1} cannot be stored in WarpData')


class RegionWarps(unittest.TestCase):
    def test_street_side_of_doors(self):
        """A registered door needs a free tile south of it before UP can fire."""
        tiles = dict(attributes('gTileset_'))
        checked = 0
        for area in self.maps.values():
            layout = self.layouts[area['layout']]
            width = layout['width']
            data = (DATA.parent / layout['blockdata_filepath']).read_bytes()
            fixed = {(o['x'], o['y']) for o in area['object_events']
                     if str(o['flag']) == '0' and not (o['movement_range_x'] or o['movement_range_y'])}
            for warp in area['warp_events']:
                x, y = warp['x'], warp['y']
                tile = struct.unpack_from('<H', data, 2 * (y * width + x))[0] & 1023
                behavior = (tiles[layout['primary_tileset']][tile] if tile < 640
                            else tiles[layout['secondary_tileset']][tile - 640])
                if behavior != 0x69:  # MB_WARP_DOOR
                    continue
                with self.subTest(area=area['name'], door=(x, y)):
                    checked += 1
                    self.assertLess(y + 1, layout['height'])
                    south = struct.unpack_from('<H', data, 2 * ((y + 1) * width + x))[0]
                    self.assertFalse(south & 0xC00, 'solid doorstep')
                    self.assertNotIn((x, y + 1), fixed, 'permanent NPC on doorstep')
        self.assertGreaterEqual(checked, 201)

    def test_ampharos_surf_corridor(self):
        # Old water warps used invisible walls behind the arrow tiles.
        # The new edge connection must stay reachable across all nine lanes.
        layouts = json.loads((DATA / 'layouts/layouts.json').read_bytes())['layouts']
        for name, direction, target, offset, start, depth in (
            ('Johto_Route40', 'down', 'MAP_JOHTO_ROUTE41', -25, 12, 10),
            ('Johto_Route41', 'up', 'MAP_JOHTO_ROUTE40', 25, 37, 12),
        ):
            header = json.loads((DATA / 'maps' / name / 'map.json').read_bytes())
            self.assertIn(dict(direction=direction, map=target, offset=offset), header['connections'])
            layout = next(row for row in layouts if row.get('id') == header['layout'])
            tiles = (DATA.parent / layout['blockdata_filepath']).read_bytes()
            for step in range(depth):
                y = step if direction == 'up' else layout['height'] - 1 - step
                pos = 2 * (layout['width'] * y + start)
                with self.subTest(route=name, row=y):
                    self.assertEqual(struct.unpack_from('<9H', tiles, pos), (0x112B,) * 9)

    def test_regional_round_trips(self):
        """Check topology only. Terrain, flags and obstacles still need gameplay tests."""
        for prefix, start in [('MAP_JOHTO_', 'MAP_JOHTO_NEW_BARK_TOWN'),
                              ('MAP_HOENN_', 'MAP_HOENN_LITTLEROOT_TOWN')]:
            graph = {key: set() for key in self.maps if key.startswith(prefix)}
            reverse = {key: set() for key in graph}
            for key, edges in graph.items():
                area = self.maps[key]
                edges.update(w['dest_map'] for w in area['warp_events'])
                edges.update(c['map'] for c in area['connections'] or [])
                if key in ('MAP_HOENN_SLATEPORT_CITY_HARBOR', 'MAP_HOENN_FARAWAY_ISLAND_ENTRANCE'):
                    ferry = (DATA/'maps'/area['name']/'scripts.inc').read_text(encoding='utf-8')
                    edges.update(re.findall(r'^\s*warp (MAP_HOENN_\w+),', ferry, re.M))
                # Alph drops are coordinate triggers, not warp events.
                if key.startswith('MAP_JOHTO_RUINS_OF_ALPH_'):
                    scripts = (DATA / 'maps' / area['name'] / 'scripts.inc').read_text(encoding='utf-8')
                    for event in area['coord_events']:
                        label = event['script']
                        if '_Drop' in label:
                            body = scripts.split(label + '::', 1)[1].split('\n\n', 1)[0]
                            edges.update(re.findall(r'^\s*warp (MAP_\w+),', body, re.M))
                for target in edges:
                    reverse[target].add(key)
            for direction, links in [('outbound', graph), ('return', reverse)]:
                with self.subTest(start=start, direction=direction):
                    reached = {start}
                    pending = [start]
                    while pending:
                        new = links[pending.pop()] - reached
                        pending.extend(new)
                        reached.update(new)
                    self.assertSetEqual(set(graph), reached)

    @classmethod
    def setUpClass(cls):
        groups = read('maps/map_groups.json')
        cls.names = [name for group in groups['group_order'] for name in groups[group]
                     if name.startswith(PREFIXES)]
        cls.maps = {m['id']: m for name in cls.names
                    for m in [read(f'maps/{name}/map.json')]}
        cls.layouts = {row['id']: row for row in read('layouts/layouts.json')['layouts'] if 'id' in row}

    def test_saved_ids_fit_signed_bytes(self):
        groups = read('maps/map_groups.json')
        check_slot_count('group_order', groups['group_order'])
        for group in groups['group_order']:
            if any(name.startswith(PREFIXES) for name in groups[group]):
                self.assertLessEqual(len(groups[group]), 127, f"{group}: slot 127 aliases MAP_DYNAMIC")
        for name, header in self.maps.items():
            check_slot_count(name, header['warp_events'])

    def test_first_invalid_slot(self):
        check_slot_count('last valid ID', range(128))
        with self.assertRaisesRegex(ValueError, 'ID 128'):
            check_slot_count('overflow', range(129))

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
