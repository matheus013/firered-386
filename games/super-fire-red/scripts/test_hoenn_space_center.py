"""Enter Mossdeep Space Center from the exterior, climb the stairs and walk back."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = 'MAP_HOENN_MOSSDEEP_CITY'
GROUND, UPPER = (CITY + '_SPACE_CENTER_' + floor for floor in ('1F', '2F'))
START = (CITY, 64, 16)


def plan():
    steps = []

    def enter(key, area, x, y):
        steps.append((key, 'MAP', area, x, y, 0))

    def walk(commands):
        _, _, area, x, y, _ = steps[-1]
        for token in commands.split():
            key, dx, dy = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                           'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}[token[0]]
            for _ in range(int(token[1:])):
                x += dx
                y += dy
                steps.append((key, 'POS', area, x, y, 0))

    enter('UP', GROUND, 7, 9)
    walk('U7 R6')
    enter('UP', UPPER, 13, 2)
    # Follow the aisle past the radio scientist to Jirachi's crystal.
    walk('D1 L7')
    steps[-1] = ('LEFT', 'MAP', UPPER, 6, 3, 0)
    walk('R7 D3 L6')
    steps[-1] = ('LEFT', 'MAP', UPPER, 7, 6, 0)
    walk('R6 U4')
    enter('UP', GROUND, 13, 2)
    walk('L5 D7')
    enter('DOWN', *START)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a fresh disposable build with DEWFORD_ACTIVE unset')
    out = build / 'space'
    out.mkdir(exist_ok=True)
    steps = [] if args.baseline else plan()
    shots = driver.instrument(build, steps, START, source=build if args.baseline else driver.GAME)
    run_cases(build, out, 1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [64, 16, 0]:
        raise RuntimeError((done, list(row[2:7]), steps[done-1] if done else 'start'))
    for i in range(len(shots)):
        if not (out/f'sea-case1-step{i}.png').stat().st_size:
            raise RuntimeError(f'Missing capture {i}')
    print('PASS', 'baseline' if args.baseline else 'Space Center', len(steps), 'inputs', len(shots), 'captures')


if __name__ == '__main__':
    main()
