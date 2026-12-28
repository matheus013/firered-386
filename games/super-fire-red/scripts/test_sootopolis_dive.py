"""Run mGBA in a disposable build. Only the initial Surf position is injected."""
from pathlib import Path
import argparse
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

ROUTE = 'MAP_HOENN_ROUTE126'
FLOOR = 'MAP_HOENN_UNDERWATER_ROUTE126'
CAVE = 'MAP_HOENN_UNDERWATER_SOOTOPOLIS_CITY'
CITY = 'MAP_HOENN_SOOTOPOLIS_CITY'
STEPS = [
    ('A', 'MAP', FLOOR, 45, 66, 0),
    ('UP', 'MAP', CAVE, 9, 8, 0),
    ('UP', 'MAP', CAVE, 9, 7, 0),
    ('UP', 'MAP', CAVE, 9, 6, 0),
    ('B', 'MAP', CITY, 29, 53, 1),
    ('A', 'MAP', CAVE, 9, 6, 0),
    ('DOWN', 'MAP', CAVE, 9, 7, 0),
    ('DOWN', 'MAP', CAVE, 9, 8, 0),
    ('DOWN', 'MAP', FLOOR, 45, 66, 0),
    ('B', 'MAP', ROUTE, 45, 66, 1),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build / 'dive'
    out.mkdir(exist_ok=True)
    shots = driver.instrument(build, STEPS, (ROUTE, 45, 66))
    path = build / 'src/main.c'
    src = driver.replace_once(path.read_text(), '45, 66, 0, 1}', '45, 66, 1, 1}')
    src = src.replace('DPAD_A,', 'A_BUTTON,').replace('DPAD_B,', 'B_BUTTON,')
    src = driver.replace_once(src, 'if (step->surfing && !surf)', 'if (step->keys == A_BUTTON || step->keys == B_BUTTON)\n        gPilotKeys = field && sCoastFrames % 30 == 1 ? step->keys : 0;\n    else if (step->surfing && !surf)')
    path.write_text(src)
    run_cases(build, out, 1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('No final emulator record')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(STEPS)+1:
        raise RuntimeError((done, list(row[2:7]), STEPS[done-1] if done else 'start'))
    for i in range(len(shots)):
        if not (out / f'sea-case1-step{i}.png').exists():
            raise RuntimeError(f'Missing capture {i}')
    print('PASS Route 126 to Sootopolis and back', len(shots), 'captures')


if __name__ == '__main__':
    main()
