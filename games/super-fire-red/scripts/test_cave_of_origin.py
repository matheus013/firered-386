"""Exercise the three Cave of Origin maps via D-pad from Sootopolis and back."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = 'MAP_HOENN_SOOTOPOLIS_CITY'
ENTRY, FLOOR, BASEMENT = ('MAP_HOENN_CAVE_OF_ORIGIN_' + part for part in ('ENTRANCE', '1F', 'B1F'))


def plan():
    steps = []

    def walk(area, x, y, commands):
        for token in commands.split():
            key, dx, dy = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                           'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}[token[0]]
            for _ in range(int(token[1:])):
                x += dx
                y += dy
                steps.append((key, 'POS', area, x, y, 0))

    steps.append(('UP', 'MAP', ENTRY, 9, 20, 0))
    walk(ENTRY, 9, 20, 'U14')
    steps.append(('UP', 'MAP', FLOOR, 11, 17, 0))
    walk(FLOOR, 11, 17, 'U2 L4 U9 R6 U1')
    steps.append(('RIGHT', 'MAP', BASEMENT, 9, 3, 0))
    walk(BASEMENT, 9, 3, 'D1 L4 D1 L1 D7 R1 D1 R3 D1 R1')
    steps[-1] = ('RIGHT', 'MAP', BASEMENT, 9, 14, 0)
    walk(BASEMENT, 9, 14, 'L1 U1 L3 U1 L1 U7 R1 U1 R4')
    steps.append(('UP', 'MAP', FLOOR, 14, 5, 0))
    walk(FLOOR, 14, 5, 'L1 D1 L6 D9 R4 D2')
    steps.append(('DOWN', 'MAP', ENTRY, 9, 6, 0))
    walk(ENTRY, 9, 6, 'D14')
    steps.append(('DOWN', 'MAP', CITY, 31, 17, 0))
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build / 'origin'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build, steps, (CITY, 31, 17))
    run_cases(build, out, 1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [31, 17, 0]:
        raise RuntimeError((done, list(row[2:7]), steps[done-1] if done else 'start'))
    for i in range(len(shots)):
        if not (out/f'sea-case1-step{i}.png').stat().st_size:
            raise RuntimeError(f'Missing capture {i}')
    print('PASS Cave of Origin round trip', len(steps), 'inputs', len(shots), 'captures')


if __name__ == '__main__':
    main()
