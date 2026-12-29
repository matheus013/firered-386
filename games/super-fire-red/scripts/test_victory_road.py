"""Exercise both Victory Road doors and all seven ladder pairs in isolated mGBA runs."""
import argparse
import json
from pathlib import Path
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases

CITY = 'MAP_HOENN_EVER_GRANDE_CITY'
F1, B1, B2 = ('MAP_HOENN_VICTORY_ROAD_' + name for name in ('1F', 'B1F', 'B2F'))
DOORS = [
    [(CITY, 18, 42), ('UP', F1, 15, 40), ('DOWN', CITY, 18, 42)],
    [(CITY, 18, 28), ('UP', F1, 39, 5), ('DOWN', CITY, 18, 28)],
]
LADDERS = [
    [(F1, 21, 31), ('DOWN', B1, 20, 21), ('RIGHT', B1, 21, 21), ('LEFT', F1, 21, 32)],
    [(F1, 42, 37), ('DOWN', B1, 42, 25), ('DOWN', B1, 42, 26), ('UP', F1, 42, 38)],
    [(F1, 9, 13), ('DOWN', B1, 8, 3), ('DOWN', B1, 8, 4), ('UP', F1, 9, 14)],
    [(B1, 30, 26), ('UP', B2, 30, 25), ('DOWN', B2, 30, 26), ('UP', B1, 30, 25)],
    [(B1, 17, 17), ('UP', B2, 19, 12), ('DOWN', B2, 19, 13), ('UP', B1, 17, 16)],
    [(B1, 42, 3), ('UP', B2, 43, 2), ('DOWN', B2, 43, 3), ('UP', B1, 42, 2)],
    [(B1, 5, 25), ('DOWN', B2, 5, 26), ('RIGHT', B2, 6, 26), ('LEFT', B1, 5, 26)],
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build / 'victory'
    out.mkdir(exist_ok=True)
    run_paths(build, out, DOORS + LADDERS)


def run_paths(build, out, paths, baseline=False, *, checkpoints=False, timeout=180):
    starts, steps, ends, final_surf = [], [], [], []
    for path in paths:
        name, x, y = path[0][:3]
        starts.append(f'case {len(starts)+1}: SetWarpDestination(MAP_GROUP({name}), MAP_NUM({name}), -1, {x}, {y}); break;')
        for i, (key, name, x, y, *flags) in enumerate([('', *path[0]), *path[1:]], 1):
            surfing, = flags or [0]
            # Long paths still validate every tile. Limit screenshots to room changes and endpoints.
            if checkpoints:
                if i == 1:
                    shot = 0
                capture = i in (1, len(path)) or (i > 2 and name != path[i-2][1])
                shot += int(capture)
                i = shot if capture else 0
            if surfing not in (0, 1) or i > 255:
                raise ValueError('Invalid Surf state or screenshot ID')
            button = 'DPAD_' + key if key else '0'
            steps.append(f'{{{button}, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, {surfing}, {i}}}')
        ends.append(len(steps))
        final_surf.append(surfing)
    driver.instrument(build, [], source=build if baseline else driver.GAME)
    p = build / 'src/main.c'
    source = p.read_text()
    anchor = 'static const struct CoastStep sCoastSteps[] = {'
    a = source.index(anchor)
    b = source.index('};', a)
    source = (source[:a] + 'static const u16 sStops[] = {0, ' + ', '.join(map(str, ends)) + '};\n'
              + anchor + ',\n'.join(steps) + source[b:])
    source = driver.replace_once(source, '    gPilotStage = 1;', '    sCoastIndex = sStops[gPilotCase-1];\n    gPilotStage = 1;')
    source = driver.replace_once(source, '++sCoastIndex == ARRAY_COUNT(sCoastSteps)', '++sCoastIndex == sStops[gPilotCase]')
    p.write_text(source)
    p = build / 'src/overworld.c'
    source = p.read_text()
    a = source.index('    SetWarpDestination(', source.index('void CoastSetup(void)\n{'))
    b = source.index(';', a) + 1
    p.write_text(source[:a] + '    extern volatile u32 gPilotCase;\n    switch (gPilotCase) {\n'
                 + '\n'.join(starts) + '\n    }' + source[b:])
    run_cases(build, out, len(ends), timeout)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    failures = []
    for i, (number, data) in enumerate(records):
        row = bytes.fromhex(data)
        if int(number) != i+1 or int.from_bytes(row[:2], 'little') != ends[i] or row[7] or row[6] != final_surf[i]:
            failures.append((number, list(row[:8])))
    if len(records) != len(ends) or failures:
        raise RuntimeError((len(records), failures))
    print('PASS', len(ends), 'independent round trips')


if __name__ == '__main__':
    main()
