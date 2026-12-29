"""Check travel through the 17 mountain rooms from the four outside doors."""
import argparse
from collections import deque
from pathlib import Path
import json
import struct
import unittest

GAME = Path(__file__).resolve().parents[1]
DIRECTIONS = [('UP', 0, -1), ('DOWN', 0, 1), ('LEFT', -1, 0), ('RIGHT', 1, 0)]


def read_map(name):
    return json.loads((GAME / 'data/maps' / ('Hoenn_' + name) / 'map.json').read_text())


def walk(name, start, end):
    """Reach an exit from inside a room, avoiding every other warp."""
    data = (GAME / 'data/layouts' / ('Hoenn_' + name) / 'map.bin').read_bytes()
    width = 26 if name.startswith('Meteor') else 20 if name.startswith('Mirage') else (
        24 if name.endswith(('Exterior', 'Summit')) else 22)
    m = read_map(name)
    blocked = {(w['x'], w['y']) for w in m['warp_events']} - {end}
    queue = deque([(start, [])])
    seen = set()
    while queue:
        (x, y), path = queue.popleft()
        for key, dx, dy in DIRECTIONS:
            pos = (x + dx, y + dy)
            if pos in blocked or pos in seen:
                continue
            if struct.unpack_from('<H', data, 2 * (pos[0] + width * pos[1]))[0] & 0xc00:
                continue
            steps = path + [(key, m['id'], *pos)]
            if pos == end:
                return steps
            seen.add(pos)
            queue.append((pos, steps))
    raise AssertionError((name, start, end))


def journey(names):
    """0x65/0x64 warp pads need a second movement, ladders warp on contact."""
    pad_rooms = {'MtPyre_Exterior', 'MtPyre_Summit'}
    path = []
    for a, b in zip(names, names[1:]):
        src, dst = read_map(a), read_map(b)
        w = next(t for t in src['warp_events'] if t['dest_map'] == dst['id'])
        reverse = dst['warp_events'][int(w['dest_warp_id'])]
        assert reverse['dest_map'] == src['id']
        x, y = w['x'], w['y']
        arrival = (reverse['x'], reverse['y'] + int(b.startswith('Route')))
        if a.startswith('Route'):
            path.append((src['id'], x, y + 1))
            key = 'UP'
        else:
            here = path[-1][-2:]
            # When retracing the same ladder, step off it before returning.
            is_pad = b.startswith('Route') or a in pad_rooms
            if here != (x, y) or not is_pad:
                path += walk(a, here, (x, y))
            if is_pad:
                key = 'UP' if b.endswith('Summit') else 'DOWN'
            else:
                key = path.pop()[0]
        path.append((key, dst['id'], *arrival))
    return path


def paths():
    a, b, c, d, e = ['MeteorFalls_' + s for s in ('1F_1R', '1F_2R', 'B1F_1R', 'B1F_2R', 'StevensCave')]
    yield journey(['Route114', a, e, a, b, c, d, c, a, 'Route115'])
    yield journey(['Route115', a, c, b, a, 'Route114'])
    for route, rooms in [
        ('Route111', [f'MirageTower_{i}F' for i in range(1, 5)]),
        ('Route122', [f'MtPyre_{i}F' for i in range(1, 7)]),
        ('Route122', ['MtPyre_1F', 'MtPyre_Exterior', 'MtPyre_Summit']),
    ]:
        outward = [route, *rooms]
        yield journey(outward + outward[-2::-1])


class MountainPaths(unittest.TestCase):
    def test_coverage(self):
        rooms = {s[1] for p in paths() for s in p[1:] if 'ROUTE' not in s[1]}
        self.assertEqual(len(rooms), 17)


if __name__ == '__main__':
    import test_dewford_journey as driver
    from test_victory_road import run_paths
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build / 'mountains'
    out.mkdir(exist_ok=True)
    run_paths(build, out, list(paths()), checkpoints=True, timeout=300)

