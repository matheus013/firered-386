"""Check Hoenn's installed border geometry and warp graph without building a ROM.

An open cell pair is a necessary condition only. This does not model movement
inside a map, directional tile behaviors, Surf availability or story flags.
"""
import json
from pathlib import Path
import struct
import unittest


GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
REVERSE = {'right': 'left', 'left': 'right', 'up': 'down', 'down': 'up',
           'dive': 'emerge', 'emerge': 'dive'}
# Map headers also describe neighboring scenery. These borders do not support
# direct crossings. In particular, Verdanturf connects via Rusturf Tunnel.
SCENERY = {
    ('MAP_HOENN_ROUTE112', 'MAP_HOENN_ROUTE113'),
    ('MAP_HOENN_ROUTE115', 'MAP_HOENN_ROUTE114'),
    ('MAP_HOENN_VERDANTURF_TOWN', 'MAP_HOENN_ROUTE116'),
}


def crossings(source, destination, direction, offset):
    """Indices on the source border with a matching elevation across the seam."""
    width, _, cells = source
    other_width, _, other_cells = destination
    if direction == 'up':
        first = cells[:width]
        second = other_cells[-other_width:]
    elif direction == 'right':
        first = cells[width - 1::width]
        second = other_cells[::other_width]
    else:
        raise ValueError(direction)
    for i, a in enumerate(first):
        j = i - offset
        if not 0 <= j < len(second):
            continue
        b = second[j]
        if not ((a | b) & 0xC00) and (a >> 12) == (b >> 12):
            yield i


class HoennConnectivity(unittest.TestCase):
    def test_warp_storage_limits(self):
        # SaveBlock1.WarpData stores both numbers as signed bytes.
        groups = json.loads((GAME / 'data/maps/map_groups.json').read_text())
        self.assertLessEqual(len(groups['group_order']), 128)
        for group in groups['group_order']:
            self.assertLessEqual(len(groups[group]), 128, group)

    def test_eastern_centers(self):
        locations = json.loads((GAME / 'src/data/heal_locations.json').read_text())['heal_locations']
        for town in ('EverGrandeCity', 'SootopolisCity', 'PacifidlogTown', 'MossdeepCity'):
            directory = GAME / 'data/maps' / ('Hoenn_' + town)
            city = json.loads((directory / 'map.json').read_text())
            center = directory.with_name(directory.name + '_PokemonCenter_1F')
            interior = json.loads((center / 'map.json').read_text())
            heal, = [entry for entry in locations if entry.get('respawn_map') == interior['id']]
            door, = [warp for warp in city['warp_events'] if warp['dest_map'] == interior['id']]
            self.assertEqual((heal['map'], heal['x'], heal['y']), (city['id'], door['x'], door['y'] + 1))
            self.assertEqual(interior['object_events'][heal['respawn_npc'] - 1]['graphics_id'], 'OBJ_EVENT_GFX_NURSE')
            self.assertIn('setrespawn ' + heal['id'], (center / 'scripts.inc').read_text())
            flag = city['id'].replace('MAP_HOENN_', 'FLAG_WORLD_MAP_')
            self.assertIn('setworldmapflag ' + flag, (directory / 'scripts.inc').read_text())

    def test_offsets_clipping_and_blocked_cells(self):
        # The only opening has a positive horizontal offset and a negative
        # vertical offset. A wraparound at -1 must not manufacture a crossing.
        a = (2, 2, [0x3000, 0x1000, 0x3400, 0x1400])
        b = (2, 2, [0x3000, 0x3000, 0x1000, 0x3000])
        self.assertEqual(list(crossings(a, b, 'up', 1)), [1])
        self.assertEqual(list(crossings(a, b, 'right', -1)), [0])
        self.assertEqual(list(crossings(a, b, 'right', 0)), [])
        self.assertEqual(list(crossings(a, b, 'up', 2)), [])
        self.assertEqual(list(crossings(a, (2, 2, [0x1400] * 4), 'up', 1)), [])

    def test_registered_maps(self):
        groups = json.loads((GAME / 'data/maps/map_groups.json').read_text())
        names = [name for group in groups['group_order'] for name in groups[group]
                 if name.startswith('Hoenn_')]
        layouts = {l['id']: l for l in json.loads(
            (GAME / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in l}
        maps, grids = {}, {}
        for name in names:
            m = json.loads((GAME / 'data/maps' / name / 'map.json').read_text())
            self.assertNotIn(m['id'], maps)
            maps[m['id']] = m
            layout = layouts[m['layout']]
            w, h = layout['width'], layout['height']
            data = (GAME / layout['blockdata_filepath']).read_bytes()
            grids[m['id']] = w, h, struct.unpack(f'<{w*h}H', data)

        graph = {key: set() for key in maps}
        # Faraway Island is linked by NPC scripts rather than border/door events.
        # Check both the boarding NPC and the actual destination, including return.
        harbor = 'MAP_HOENN_SLATEPORT_CITY_HARBOR'
        island = 'MAP_HOENN_FARAWAY_ISLAND_ENTRANCE'
        for source, label, sx, sy, dest, x, y in (
            (harbor, 'Faraway_Board', 16, 11, island, 13, 38),
            (island, 'Faraway_Return', 13, 39, harbor, 16, 12),
        ):
            area = maps[source]
            self.assertIn((label, sx, sy), [(o['script'], o['x'], o['y']) for o in area['object_events']])
            script = (GAME / 'data/maps' / area['name'] / 'scripts.inc').read_text(encoding='utf8')
            body = script.split(label + '::', 1)[1].split('\n\n', 1)[0]
            self.assertIn(f'warp {dest}, {x}, {y}', [line.strip() for line in body.splitlines()])
            width, height, grid = grids[dest]
            self.assertTrue(0 <= x < width and 0 <= y < height)
            self.assertFalse(grid[y * width + x] & 0xC00)
            self.assertNotIn((x, y), [(o['x'], o['y']) for o in maps[dest]['object_events']])
            graph[source].add(dest)
        borders, blocked = set(), set()
        warp_count = 0
        for key, m in maps.items():
            for edge in m['connections'] or []:
                dest, direction, offset = edge['map'], edge['direction'], edge['offset']
                self.assertIn(dest, maps)
                reverse = [(r['map'], r['direction'], r['offset'])
                           for r in maps[dest]['connections'] or []]
                self.assertIn((key, REVERSE[direction], -offset), reverse, (key, edge))
                if direction == 'dive':
                    self.assertEqual(offset, 0)
                    self.assertEqual(maps[dest]['map_type'], 'MAP_TYPE_UNDERWATER')
                    chambers = {
                        'MAP_HOENN_SOOTOPOLIS_CITY': ('MAP_HOENN_UNDERWATER_SOOTOPOLIS_CITY', (29, 53), (9, 6)),
                        'MAP_HOENN_SEAFLOOR_CAVERN_ENTRANCE': ('MAP_HOENN_UNDERWATER_SEAFLOOR_CAVERN', (10, 17), (6, 5)),
                    }
                    if key in chambers:
                        chamber, surface, floor = chambers[key]
                        self.assertEqual(dest, chamber)
                        for mid, x, y in ((key, *surface), (dest, *floor)):
                            width, height, cells = grids[mid]
                            self.assertTrue(0 <= x < width and 0 <= y < height)
                            self.assertFalse(cells[y * width + x] & 0xC00)
                    else:
                        self.assertEqual(grids[key][:2], grids[dest][:2])
                    graph[key].add(dest)
                    graph[dest].add(key)
                    continue
                if direction not in ('up', 'right'):
                    continue
                borders.add((key, dest))
                if not list(crossings(grids[key], grids[dest], direction, offset)):
                    blocked.add((key, dest))
                    continue
                graph[key].add(dest)
                graph[dest].add(key)

            for warp in m['warp_events']:
                warp_count += 1
                width, height, _ = grids[key]
                self.assertTrue(0 <= warp['x'] < width and 0 <= warp['y'] < height, (key, warp))
                dest = warp['dest_map']
                index = int(warp['dest_warp_id'])
                self.assertIn(dest, maps)
                target = maps[dest]['warp_events']
                self.assertTrue(0 <= index < len(target), (key, warp))
                # Two intentional shortcuts take the player back to the entrance.
                if (key, warp['x'], warp['y']) in {
                    ('MAP_HOENN_SEAFLOOR_CAVERN_ROOM4', 10, 15),
                    ('MAP_HOENN_SEAFLOOR_CAVERN_ROOM6', 14, 8),
                }:
                    self.assertEqual((dest, index), ('MAP_HOENN_SEAFLOOR_CAVERN_ENTRANCE', 0))
                    self.assertEqual(target[index]['dest_map'], 'MAP_HOENN_SEAFLOOR_CAVERN_ROOM1')
                elif (key, warp['x'], warp['y']) == ('MAP_HOENN_AQUA_HIDEOUT_B2F', 32, 20):
                    # The dock pad joins the entrance maze rather than returning to the dock.
                    self.assertEqual((dest, index), ('MAP_HOENN_AQUA_HIDEOUT_B1F', 4))
                    self.assertEqual((target[index]['dest_map'], int(target[index]['dest_warp_id'])),
                                     (dest, 7))
                else:
                    self.assertEqual(target[index]['dest_map'], key, (key, warp))
                graph[key].add(dest)

        self.assertEqual(blocked, SCENERY)
        self.assertGreaterEqual(len(borders - blocked), 36)
        self.assertGreaterEqual(len(maps), 62)
        self.assertGreaterEqual(warp_count, 111)
        reached = {'MAP_HOENN_LITTLEROOT_TOWN'}
        pending = list(reached)
        while pending:
            for neighbor in graph[pending.pop()] - reached:
                reached.add(neighbor)
                pending.append(neighbor)
        self.assertEqual(set(maps) - reached, set())


if __name__ == '__main__':
    unittest.main()
