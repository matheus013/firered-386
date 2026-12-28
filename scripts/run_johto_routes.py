"""Exercise the two new Johto corridors using a disposable copy of a GBA build."""
import argparse
from collections import deque
from pathlib import Path
import subprocess

import test_johto_journey as journey
from test_johto_routes import GAME, attributes, grid


def walk(cells, origin, goal):
    start = origin, cells[origin]
    queue = deque([start])
    prev = {start: None}
    while queue:
        state = queue.popleft()
        (x, y), z = state
        if (x, y) == goal:
            result = []
            while prev[state]:
                state, key, cell = prev[state]
                result.append((key, *cell))
            return result[::-1]
        for key, cell in [('LEFT', (x-1, y)), ('RIGHT', (x+1, y)), ('UP', (x, y-1)), ('DOWN', (x, y+1))]:
            if cell not in cells or (z and cells[cell] not in (0, 15, z)):
                continue
            nxt = cell, z if cells[cell] == 15 else cells[cell]
            if nxt not in prev:
                prev[nxt] = state, key, cell
                queue.append(nxt)
    raise ValueError((origin, goal))


STARTS = {'reception': ('ROUTE26NORTH', 12, 6), 'cliff': ('CIANWOOD_CITY', 14, 36)}


def plan(route):
    tiles = dict(attributes())
    name, x, y = STARTS[route]
    steps = []

    def cross(key, target, a, b):
        nonlocal name, x, y
        name, x, y = target, a, b
        steps.append((key, 'MAP', 'MAP_JOHTO_' + name, x, y, 0))

    def go(a, b):
        nonlocal x, y
        for key, x, y in walk(dict(grid(name, tiles)), (x, y), (a, b)):
            steps.append((key, 'POS', 'MAP_JOHTO_' + name, x, y, 0))

    if route == 'reception':
        cross('UP', 'RECEPTION_GATE', 11, 19)
        go(1, 9)
        cross('DOWN', 'ROUTE28', 53, 13)
        go(52, 13)
        go(53, 13)
        cross('UP', 'RECEPTION_GATE', 1, 9)
        go(11, 19)
        cross('DOWN', 'ROUTE26NORTH', 12, 6)
    else:
        cross('LEFT', 'CLIFF_EDGE_GATE', 26, 11)
        go(6, 26)
        cross('DOWN', 'ROUTE47', 106, 33)
        go(85, 34)
        cross('UP', 'CLIFF_EDGE_CAVE', 34, 11)
        go(32, 9)
        cross('UP', 'CLIFF_EDGE_CAVE', 8, 8)
        go(10, 11)
        cross('DOWN', 'ROUTE47', 85, 29)
        go(55, 0)
        cross('UP', 'ROUTE48', 36, 31)
        go(22, 0)
        steps[-1] = (steps[-1][0], 'DOOR', *steps[-1][2:])  # Capture the northern turnaround.
        go(36, 31)
        cross('DOWN', 'ROUTE47', 55, 0)
        go(85, 29)
        cross('UP', 'CLIFF_EDGE_CAVE', 10, 11)
        go(8, 9)
        cross('UP', 'CLIFF_EDGE_CAVE', 32, 8)
        go(34, 11)
        cross('DOWN', 'ROUTE47', 85, 34)
        go(106, 33)
        cross('UP', 'CLIFF_EDGE_GATE', 6, 26)
        go(26, 11)
        cross('UP', 'CIANWOOD_CITY', 14, 36)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('route', choices=STARTS)
    args = parser.parse_args()
    build = args.build.resolve()
    if journey.driver.ACTIVE or build == GAME or not (build / 'pokefirered.elf').is_file():
        parser.error('Provide a disposable compiled test build and unset DEWFORD_ACTIVE')
    journey.OUT = build / ('johto-' + args.route)
    journey.OUT.mkdir(exist_ok=True)
    report = journey.OUT / 'results.json'
    report.write_text('{"status":"running"}\n')
    steps = plan(args.route)
    name, x, y = STARTS[args.route]
    shots = journey.instrument_rom(build, steps, ('MAP_JOHTO_' + name, x, y))
    print(args.route, shots, flush=True)
    with (journey.OUT / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    journey.run(build, steps, shots, report)


if __name__ == '__main__':
    main()
