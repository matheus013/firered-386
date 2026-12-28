"""Walk from New Bark to Cherrygrove and Violet and back in a single mGBA session."""
from collections import deque
import json
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

if __package__:
    from .test_johto_connectivity import GAME, MAPS, ROAD, adjacent, footpaths
else:
    from test_johto_connectivity import GAME, MAPS, ROAD, adjacent, footpaths

with patch.object(sys, 'path', [str(GAME / 'scripts'), *sys.path]):
    import test_dewford_journey as driver


START = ROAD[0], 20, 12
CHERRY = ROAD[2], 47, 8
VIOLET = ROAD[-1], 39, 46
OUT = GAME / 'output/tests/johto-journey'
instrument_rom = driver.instrument


def walk(cells, start, goal):
    pending = deque([start])
    previous = {start: None}
    while pending:
        here = pending.popleft()
        if here == goal:
            break
        for dest in adjacent(here, cells):
            if dest in cells and dest not in previous:
                previous[dest] = here
                pending.append(dest)
    if goal not in previous:
        raise ValueError(f'No clear path from {start} to {goal}')
    path = []
    while goal != start:
        path.append(goal)
        goal = previous[goal]
    return path[::-1]


def plan():
    cells = footpaths()
    for name in ROAD:
        for obj in MAPS[name]['object_events']:
            if 'WANDER' not in obj['movement_type']:
                continue
            rx, ry = obj['movement_range_x'], obj['movement_range_y']
            for x in range(obj['x'] - rx, obj['x'] + rx + 1):
                for y in range(obj['y'] - ry, obj['y'] + ry + 1):
                    cells.pop((name, x, y), None)
    path = [START] + walk(cells, START, CHERRY) + walk(cells, CHERRY, VIOLET)
    path.extend(path[-2::-1])
    steps = []
    for (name, x, y), (dest, a, b) in zip(path, path[1:]):
        if (dest, a, b) not in adjacent((name, x, y), cells):
            raise ValueError(f'Blocked return from {(name, x, y)} to {(dest, a, b)}')
        if name == dest:
            key = {(1, 0): 'RIGHT', (-1, 0): 'LEFT', (0, 1): 'DOWN', (0, -1): 'UP'}[a - x, b - y]
        elif ROAD[5] in (name, dest):
            key = 'LEFT' if ROAD.index(dest) > ROAD.index(name) else 'RIGHT'
        else:
            key = next(c['direction'].upper() for c in MAPS[name]['connections'] if c['map'] == dest)
        steps.append((key, 'MAP' if name != dest else 'POS', dest, a, b, 0))
    assert [s[2] for s in steps if s[1] == 'MAP'] == ROAD[1:] + ROAD[-2::-1]
    return steps


def instrument(build, steps):
    # DOOR requests a screenshot from the shared runner. Neither center is entered.
    checkpoints = [(key, 'DOOR' if (name, x, y) in (CHERRY, VIOLET) else mode, name, x, y, surf)
                   for key, mode, name, x, y, surf in steps]
    return instrument_rom(build, checkpoints, origin=START)


def run(build, steps, shots, report):
    symbols = {p[2]: p[0] for line in subprocess.check_output(
        ['arm-none-eabi-nm', 'pokefirered.elf'], cwd=build, text=True).splitlines()
        if len(p := line.split()) == 3}
    runner = build / 'johto-smoke'
    subprocess.run(['gcc', '-O2', str(GAME / 'scripts/region_pilot_smoke.c'),
                    '-o', str(runner), '-lmgba', '-lpng'], check=True)
    args = ['0x' + symbols[s] for s in ('gPilotCase', 'gPilotStage', 'gPilotResult', 'gPilotKeys', 'gPilotShot')]
    for old in OUT.glob('johto-case1-*.png'):
        old.unlink()
    with (OUT / 'emulator.log').open('w') as log:
        subprocess.run([str(runner), str(build / 'pokefirered.gba'), str(OUT / 'johto'), '1', *args],
                       stdout=log, stderr=subprocess.STDOUT, timeout=240, check=True)
    result = re.search('case=1 stage=3 text=([0-9a-f]+)', (OUT / 'emulator.log').read_text())
    if not result:
        raise RuntimeError('Journey timed out')
    row = bytes.fromhex(result[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps) + 1:
        expected = steps[done - 1] if 0 < done <= len(steps) else START
        raise RuntimeError(f'Failed step {done}: observed {list(row[2:7])}, expected {expected}')
    for i in range(len(shots)):
        if not (OUT / f'johto-case1-step{i}.png').stat().st_size:
            raise RuntimeError(f'Empty screenshot {i}')
    report.write_text(json.dumps(dict(status='passed', inputs=len(steps), checkpoints=shots,
                                      steps=steps, fixture='Repel and defeated trainer flags'), indent=2))
    print('PASS:', len(steps), 'inputs,', len(shots), 'captures')


if __name__ == '__main__':
    with patch.multiple(driver, OUT=OUT, ACTIVE=False, plan=plan, instrument=instrument, run=run):
        driver.main()
