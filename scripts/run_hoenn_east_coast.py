"""Verify continuous Surf to Route 125 via Mossdeep and back in mGBA."""
import argparse
from collections import deque
from pathlib import Path
import subprocess
import sys

from test_hoenn_east_coast import CURRENTS, DIRECTIONS, NORTH, START, load_sea, neighbors

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'games/super-fire-red/scripts'))
import test_dewford_journey as driver
sys.path.pop(0)


def plan():
    cells, maps = load_sea()
    queue = deque([START])
    previous = {START: None}
    while queue and NORTH not in previous:
        pos = queue.popleft()
        for target in neighbors(pos, maps, cells[pos]):
            if target not in previous and cells.get(target) and cells[target] not in CURRENTS:
                previous[target] = pos
                queue.append(target)
    if NORTH not in previous:
        raise ValueError('Route 125 is unreachable by free Surf')
    path = [NORTH]
    while path[-1] != START:
        path.append(previous[path[-1]])
    path = path[::-1] + path[1:]
    steps = []
    for a, b in zip(path, path[1:]):
        if a[0] == b[0]:
            key = next(k for k, delta in DIRECTIONS.items() if delta == (b[1]-a[1], b[2]-a[2]))
            mode = 'POS'
        else:
            key = next(c['direction'] for c in maps[a[0]][2] if c['map'] == b[0])
            mode = 'MAP'
        if b not in neighbors(a, maps, cells[a]):
            raise ValueError(f'Invalid reverse crossing {a} to {b}')
        steps.append((key.upper(), mode, *b, 1))
    assert [s[2] for s in steps if s[1] == 'MAP'] == [
        'MAP_HOENN_ROUTE124', 'MAP_HOENN_MOSSDEEP_CITY', 'MAP_HOENN_ROUTE125',
        'MAP_HOENN_MOSSDEEP_CITY', 'MAP_HOENN_ROUTE124', 'MAP_HOENN_LILYCOVE_CITY']
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if (driver.ACTIVE or build == driver.GAME or not (build / 'pokefirered.elf').exists()
            or 'CoastTick' not in (build / 'src/main.c').read_text()):
        parser.error('Provide a disposable coastal build with DEWFORD_ACTIVE unset')
    driver.OUT = build / 'east-results'
    driver.OUT.mkdir(exist_ok=True)
    report = driver.OUT / 'results.json'
    report.write_text('{"status":"running"}\n')
    steps = plan()
    shots = driver.instrument(build, steps, START)
    # New Game on a water cell spawns surfing. Require the flag on frame zero too.
    source = build / 'src/main.c'
    name, x, y = START
    first = f'{{0, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, 0, 1}}'
    source.write_text(driver.replace_once(source.read_text(), first, first.replace(', 0, 1}', ', 1, 1}')))
    print(f'{len(steps)} moves, checkpoints {shots}', flush=True)
    with (driver.OUT / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    driver.run(build, steps, shots, report, expected_shots=8, route='Lilycove to Route 125 and back')


if __name__ == '__main__':
    main()
