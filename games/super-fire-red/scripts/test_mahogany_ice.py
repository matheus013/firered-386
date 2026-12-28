"""Walk both ice fields in Mahogany Gym from the street and back on mGBA."""
import argparse
import struct
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths

STREET = ('MAP_JOHTO_MAHOGANY_TOWN', 10, 20)
GYM = STREET[0] + '_GYM'
KEYS = {'U':('UP',0,-1), 'D':('DOWN',0,1), 'L':('LEFT',-1,0), 'R':('RIGHT',1,0)}


def check_stops(game):
    """Check that every reachable resting tile can lead back to the door."""
    data = game/'data'
    layout = (data/'layouts/Johto_MahoganyTown_Gym/map.bin').read_bytes()
    blocks = struct.unpack('<750H', layout)
    attrs = (data/'tilesets/secondary/johto_gym_sootopolis_gym/metatile_attributes.bin').read_bytes()

    def slide(pos, dx, dy):
        x, y = pos
        while True:
            nx, ny = x + dx, y + dy
            assert 0 <= nx < 25 and 0 <= ny < 30, 'Ice slide leaves layout'
            block = blocks[ny * 25 + nx]
            if block & 0xc00:
                return x, y
            x, y = nx, ny
            tile = block & 1023
            assert tile >= 640, 'Expected a gym secondary tile'
            if attrs[(tile-640)*4] != 0x23:  # MB_ICE
                return x, y

    door = (12, 28)
    reverse = {door: set()}
    todo = [door]
    while todo:
        pos = todo.pop()
        for _, dx, dy in KEYS.values():
            stop = slide(pos, dx, dy)
            if stop not in reverse:
                reverse[stop] = set()
                todo.append(stop)
            reverse[stop].add(pos)
    assert (12, 5) in reverse, 'Leader platform unreachable'
    exits = {door}
    todo = [door]
    while todo:
        previous = reverse[todo.pop()] - exits
        exits.update(previous)
        todo.extend(previous)
    assert not reverse.keys() - exits, reverse.keys() - exits
    print('PASS', len(exits), 'reachable resting tiles with a path back to the exit')


def path(baseline):
    x, y = 12, 28
    route = [STREET, ('UP', GYM, x, y)]
    # Each token is one direction. Distances include automatic sliding.
    legs = 'U R R R R2'
    if baseline:
        legs += ' U5'
    else:
        legs += ' U3 L4 U3 U U U U U U R6 U13 L2 D10 L3 U6 U L L'
        legs += ' D D5 L7 D4 R6 D D D D D D D3 L6 D4 R4 R R R'
    for leg in legs.split():
        key, dx, dy = KEYS[leg[0]]
        distance = int(leg[1:] or 1)
        x, y = x + dx * distance, y + dy * distance
        route.append((key, GYM, x, y))
    if not baseline:
        assert ('LEFT', GYM, 12, 5) in route
        assert (x, y) == (12, 28)
        route.append(('DOWN', *STREET))
    return route


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('ice-before' if args.baseline else 'ice-after')
    out.mkdir(exist_ok=True)
    if not args.baseline:
        check_stops(driver.GAME)
    run_paths(build, out, [path(args.baseline)])
