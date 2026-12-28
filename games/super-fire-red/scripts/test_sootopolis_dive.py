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



def seafloor_rooms():
    """D-pad inputs from Room 1's south exit back to the same tile.

    Each checkpoint is a target verified by mGBA after a button press.
    Automatic movement between targets includes doors and water currents.
    """
    steps = []
    room, x, y, surfing = 1, 5, 18, 0
    directions = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                  'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}

    def checkpoint(key, number, u, v, surf=0):
        nonlocal room, x, y, surfing
        room, x, y, surfing = number, u, v, surf
        steps.append((key, 'MAP', f'MAP_HOENN_SEAFLOOR_CAVERN_ROOM{room}', x, y, surfing))

    def walk(commands):
        nonlocal x, y
        for run in commands.split():
            key, dx, dy = directions[run[0]]
            for _ in range(int(run[1:])):
                x += dx
                y += dy
                steps.append((key, 'POS', f'MAP_HOENN_SEAFLOOR_CAVERN_ROOM{room}', x, y, surfing))

    walk('R5 U2 R2 U9 L2 U4 R4 D1 R1 D3 R1 D3 R1 D3')
    checkpoint('DOWN', 5, 4, 2)
    walk('R5 D5 R4 D3 R2 D2')
    checkpoint('DOWN', 4, 4, 2)
    checkpoint('UP', 5, 15, 12)
    walk('L2 U3 L1 U1 L6 D2 L3 D6 R4 D1')
    checkpoint('DOWN', 4, 9, 11)
    walk('R4 U9')
    checkpoint('UP', 2, 4, 10)
    walk('U7 R2 U1')
    checkpoint('UP', 6, 11, 21)
    walk('U1')
    checkpoint('UP', 6, 11, 19, surf=1)
    # Follow the forced currents to the west shore.
    checkpoint('UP', 6, 14, 16, surf=1)
    checkpoint('RIGHT', 6, 19, 11, surf=1)
    checkpoint('RIGHT', 6, 8, 12, surf=1)
    checkpoint('LEFT', 6, 4, 8, surf=1)
    walk('U2')
    checkpoint('UP', 6, 4, 5)
    walk('U3')
    checkpoint('UP', 3, 4, 15)
    walk('R2 U2 R1 U8 R1 U3')
    checkpoint('UP', 8, 5, 12)
    walk('R2 U3 L2 U6')
    checkpoint('UP', 9, 5, 4)
    walk('R7 D18 L1 D4 L2 D1 L1 D1 L1 D2 L1 D8 R1 D2 R5 D1')
    # Turn around at the inner pool in Room 9.
    checkpoint('RIGHT', 9, 13, 41)
    walk('L7 U8 R1 U2 R1 U2 R1 U1 R3 U22 L3 U2 L4')
    checkpoint('DOWN', 8, 5, 3)
    walk('R1 D1 R1 D7 L2 D1')
    checkpoint('DOWN', 3, 8, 2)
    walk('L1 D9 R2 D2')
    checkpoint('DOWN', 7, 5, 2)
    walk('D1')
    checkpoint('DOWN', 7, 5, 4, surf=1)
    walk('D1')
    checkpoint('DOWN', 7, 4, 10, surf=1)
    # The final current in Room 7 lands on dry ground.
    checkpoint('RIGHT', 7, 3, 19)
    walk('D4')
    checkpoint('DOWN', 2, 11, 2)
    walk('D1 L1 D4')
    checkpoint('DOWN', 1, 6, 3)
    walk('R1 D2 R3 D1 R1 D1 R1 D9 L3 D1 L4 D1')
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--seafloor', action='store_true', help='Check Seafloor Cavern instead of Sootopolis')
    parser.add_argument('--all-rooms', action='store_true', help='Continue through all nine Seafloor rooms and back')
    args = parser.parse_args()
    if args.all_rooms:
        args.seafloor = True
    build = args.build.resolve()
    origin, steps = journey(args.seafloor)
    route, x, y = origin
    if args.seafloor:
        entrance = 'MAP_HOENN_SEAFLOOR_CAVERN_ENTRANCE'
        walk = [('UP', 'POS', entrance, 10, j, int(j >= 11)) for j in range(16, 1, -1)]
        walk.append(('UP', 'MAP', 'MAP_HOENN_SEAFLOOR_CAVERN_ROOM1', 5, 18, 0))
        if args.all_rooms:
            walk.extend(seafloor_rooms())
        walk.append(('DOWN', 'MAP', entrance, 10, 2, 0))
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
    destination = 'Room 9' if args.all_rooms else steps[4][2]
    print('PASS', route, 'to', destination, 'and back', len(steps), 'commands', len(shots), 'captures')


if __name__ == '__main__':
    main()
