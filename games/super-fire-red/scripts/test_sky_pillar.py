"""Walk from Surf on Route 131 to the Sky Pillar summit and back via both floor drops."""
import argparse
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

ROUTE = 'MAP_HOENN_ROUTE131'
PREFIX = 'MAP_HOENN_SKY_PILLAR_'
START = (ROUTE, 36, 10)


def plan():
    steps = []

    def enter(key, room, x, y):
        steps.append((key, 'MAP', PREFIX + room if room else ROUTE, x, y, 0))

    def walk(commands, surf=0):
        _, _, name, x, y, _ = steps[-1]
        for token in commands.split():
            key, dx, dy = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                           'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}[token[0]]
            for _ in range(int(token[1:])):
                x += dx
                y += dy
                steps.append((key, 'POS', name, x, y, surf))

    steps.append(('UP', 'POS', ROUTE, 36, 9, 1))
    walk('U2')
    enter('UP', 'ENTRANCE', 6, 16)
    walk('U12 R8')
    enter('DOWN', 'OUTSIDE', 17, 14)
    walk('L4 U8 R1')
    enter('UP', '1F', 6, 13)
    walk('U2 R4 U9')
    enter('UP', '2F', 10, 1)
    walk('D1 L7')
    enter('UP', '3F', 3, 1)
    walk('D10 R7 U8 R1 U1')
    enter('UP', '4F', 11, 1)
    walk('D10 L8 U7 R2')
    enter('RIGHT', '3F', 6, 4)
    walk('U2 R1')
    enter('UP', '4F', 7, 1)
    walk('D1 L4')
    enter('UP', '5F', 3, 1)
    walk('D2 L1 D9 R9 U10 L1')
    enter('UP', 'TOP', 16, 14)
    walk('D1 L4 U4 R2 U4')
    steps[-1] = ('UP', 'MAP', PREFIX + 'TOP', 14, 7, 0)
    walk('D4 L2 D4 R4')
    enter('UP', '5F', 10, 1)
    walk('D1 R1 D10 L9 U9 R1 U1')
    enter('UP', '4F', 3, 1)
    walk('D1 L2')
    enter('DOWN', '3F', 1, 3)
    walk('U1 R2')
    enter('UP', '2F', 3, 1)
    walk('D1 R7')
    enter('UP', '1F', 10, 1)
    walk('D11 L4 D1')
    enter('DOWN', 'OUTSIDE', 14, 6)
    walk('L1 D8 R4')
    enter('UP', 'ENTRANCE', 14, 4)
    walk('L5 D1 L3 D11')
    enter('DOWN', '', 36, 7)
    walk('D1')
    walk('D2', 1)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build / 'pillar'
    out.mkdir(exist_ok=True)
    steps = plan()
    shots = driver.instrument(build, steps, START)
    path = build / 'src/main.c'
    path.write_text(driver.replace_once(path.read_text(), '36, 10, 0, 1}', '36, 10, 1, 1}'))
    run_cases(build, out, 1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('No final emulator record')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [36, 10, 1]:
        raise RuntimeError((done, list(row[2:7]), steps[done-1] if done else 'start'))
    for i in range(len(shots)):
        if not (out / f'sea-case1-step{i}.png').stat().st_size:
            raise RuntimeError(f'Missing capture {i}')
    print('PASS', len(steps), 'commands', len(shots), 'captures')


if __name__ == '__main__':
    main()
