"""Run mGBA in a disposable build. Only the initial Surf position is injected."""
from pathlib import Path
import argparse
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

def journey(seafloor):
    if seafloor:
        route, x, y = 'MAP_HOENN_ROUTE128', 38, 27
        cave, u, v = 'MAP_HOENN_UNDERWATER_SEAFLOOR_CAVERN', 6, 7
        surface, a, b = 'MAP_HOENN_SEAFLOOR_CAVERN_ENTRANCE', 10, 17
    else:
        route, x, y = 'MAP_HOENN_ROUTE126', 45, 66
        cave, u, v = 'MAP_HOENN_UNDERWATER_SOOTOPOLIS_CITY', 9, 8
        surface, a, b = 'MAP_HOENN_SOOTOPOLIS_CITY', 29, 53
    floor = route.replace('HOENN_', 'HOENN_UNDERWATER_')
    return (route, x, y), [
        ('A', 'MAP', floor, x, y, 0),
        ('UP', 'MAP', cave, u, v, 0),
        ('UP', 'MAP', cave, u, v-1, 0),
        ('UP', 'MAP', cave, u, v-2, 0),
        ('B', 'MAP', surface, a, b, 1),
        ('A', 'MAP', cave, u, v-2, 0),
        ('DOWN', 'MAP', cave, u, v-1, 0),
        ('DOWN', 'MAP', cave, u, v, 0),
        ('DOWN', 'MAP', floor, x, y, 0),
        ('B', 'MAP', route, x, y, 1),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--seafloor', action='store_true', help='Check Seafloor Cavern instead of Sootopolis')
    args = parser.parse_args()
    build = args.build.resolve()
    origin, steps = journey(args.seafloor)
    route, x, y = origin
    if args.seafloor:
        entrance = 'MAP_HOENN_SEAFLOOR_CAVERN_ENTRANCE'
        walk = [('UP', 'POS', entrance, 10, j, int(j >= 11)) for j in range(16, 1, -1)]
        walk += [('UP', 'MAP', 'MAP_HOENN_SEAFLOOR_CAVERN_ROOM1', 5, 18, 0),
                 ('DOWN', 'MAP', entrance, 10, 2, 0)]
        walk += [('DOWN', 'POS', entrance, 10, j, int(j >= 11)) for j in range(3, 18)]
        steps[5:5] = walk
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build / ('seafloor' if args.seafloor else 'dive')
    out.mkdir(exist_ok=True)
    shots = driver.instrument(build, steps, origin)
    path = build / 'src/main.c'
    src = driver.replace_once(path.read_text(), f'{x}, {y}, 0, 1}}', f'{x}, {y}, 1, 1}}')
    src = src.replace('DPAD_A,', 'A_BUTTON,').replace('DPAD_B,', 'B_BUTTON,')
    src = driver.replace_once(src, 'if (step->surfing && !surf)', 'if (step->keys == A_BUTTON || step->keys == B_BUTTON)\n        gPilotKeys = field && sCoastFrames % 30 == 1 ? step->keys : 0;\n    else if (step->surfing && !surf)')
    path.write_text(src)
    run_cases(build, out, 1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('No final emulator record')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps)+1:
        raise RuntimeError((done, list(row[2:7]), steps[done-1] if done else 'start'))
    for i in range(len(shots)):
        if not (out / f'sea-case1-step{i}.png').exists():
            raise RuntimeError(f'Missing capture {i}')
    print('PASS', route, 'to', steps[4][2], 'and back', len(shots), 'captures')


if __name__ == '__main__':
    main()
