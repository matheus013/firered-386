"""Run paired coastal seam checks in a disposable copy of a GBA build.

Each independent case starts on open water, crosses by D-pad and returns.
This does not establish a continuous journey or unlock Surf in the story.
"""
import argparse
import json
from pathlib import Path
import re
import struct
import subprocess
import test_dewford_journey as driver


def seams(game):
    layouts = {v['id']: v for v in json.loads((game / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in v}
    grid = {}
    names = ['LilycoveCity', 'SlateportCity', 'PacifidlogTown'] + [f'Route{i}' for i in range(124, 135)]
    names.extend(('MossdeepCity', 'EverGrandeCity'))
    for name in names:
        m = json.loads((game / f'data/maps/Hoenn_{name}/map.json').read_text())
        layout = layouts[m['layout']]
        w, h = layout['width'], layout['height']
        grid[m['id']] = m, w, h, struct.unpack(f'<{w*h}H', (game / layout['blockdata_filepath']).read_bytes())
    for src, (m, w, h, a) in grid.items():
        for c in m['connections']:
            dest = c['map']
            if c['direction'] not in ('right', 'down') or dest not in grid:
                continue
            _, width, height, b = grid[dest]
            east = c['direction'] == 'right'
            pairs = []
            for i in range(h if east else w):
                j = i - c['offset']
                if not 0 <= j < (height if east else width):
                    continue
                x, y = (w-1, i) if east else (i, h-1)
                u, v = (0, j) if east else (j, 0)
                # Unobstructed water, elevation 1, no forced current.
                if a[y*w+x] == b[v*width+u] == 0x1170:
                    pairs.append(((src, x, y), (dest, u, v)))
            if not pairs:
                raise ValueError((src, dest, 'no common open water'))
            yield (*pairs[len(pairs)//2], 'RIGHT' if east else 'DOWN')


def instrument(build, cases, baseline):
    starts, rows = [], []
    for start, end, key in cases:
        name, x, y = start
        starts.append(f'case {len(starts)+1}: SetWarpDestination(MAP_GROUP({name}), MAP_NUM({name}), -1, {x}, {y}); break;')
        back = 'LEFT' if key == 'RIGHT' else 'UP'
        for i, (pos, button) in enumerate(((start, '0'), (end, 'DPAD_'+key), (start, 'DPAD_'+back))):
            name, x, y = start if baseline else pos
            if baseline:
                button = '0'
            rows.append(f'{{{button}, MAP_GROUP({name}), MAP_NUM({name}), {x}, {y}, 1, {i+1}}}')
    driver.instrument(build, [], source=build if baseline else driver.GAME)
    p = build / 'src/main.c'
    source = p.read_text()
    a = source.index('static const struct CoastStep sCoastSteps[] = {') + len('static const struct CoastStep sCoastSteps[] = {')
    b = source.index('};', a)
    source = source[:a] + ',\n'.join(rows) + source[b:]
    source = driver.replace_once(source, '    gPilotStage = 1;', '    sCoastIndex = 3 * (gPilotCase - 1);\n    gPilotStage = 1;')
    source = driver.replace_once(source, '++sCoastIndex == ARRAY_COUNT(sCoastSteps)', '++sCoastIndex == 3 * gPilotCase')
    p.write_text(source)
    p = build / 'src/overworld.c'
    source = p.read_text()
    a = source.index('    SetWarpDestination(', source.index('void CoastSetup(void)\n{'))
    b = source.index(';', a) + 1
    p.write_text(source[:a] + '    extern volatile u32 gPilotCase;\n    switch (gPilotCase) {\n'
                 + '\n'.join(starts) + '\n    }' + source[b:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true', help='Capture both city edges and Route 128 before Ever Grande')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    cases = list(seams(driver.GAME))
    if args.baseline:
        cases = [c for c in cases if c[0][0] in ('MAP_HOENN_LILYCOVE_CITY','MAP_HOENN_SLATEPORT_CITY')
                 or c[1][0] == 'MAP_HOENN_EVER_GRANDE_CITY']
    expected = 3 if args.baseline else 17
    if len(cases) != expected:
        raise ValueError(f'Expected {expected} sea crossings, found {len(cases)}')
    out = build / 'seams'
    out.mkdir(exist_ok=True)
    (out/'results.json').write_text('{"status":"running"}')
    instrument(build, cases, args.baseline)
    run_cases(build, out, len(cases))
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert len(records)==len(cases)
    failures=[]
    for i,(number,data) in enumerate(records,1):
        row=bytes.fromhex(data)
        if (int(number)!=i or int.from_bytes(row[:2],'little')!=i*3 or row[7] or row[6]!=1
                or not all((out/f'sea-case{i}-step{k}.png').is_file() for k in range(3))):
            failures.append((i,cases[i-1],list(row[:8])))
    (out/'results.json').write_text(json.dumps(dict(status='failed' if failures else 'passed',
        baseline=args.baseline,cases=cases,failures=failures),indent=2))
    if failures:
        raise RuntimeError(failures)
    print('PASS',len(cases),'independent cases')


def run_cases(build, out, count, timeout=180):
    with (out/'build.log').open('w') as log:
        subprocess.run(['make', '-j6'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    symbols = {row[2]: '0x'+row[0] for row in (line.split() for line in subprocess.check_output(
        ['arm-none-eabi-nm','pokefirered.elf'], cwd=build, text=True).splitlines()) if len(row)==3}
    runner = out/'runner'
    subprocess.run(['gcc','-O2',str(driver.GAME/'scripts/region_pilot_smoke.c'),'-o',str(runner),'-lmgba','-lpng'],check=True)
    for old in out.glob('sea-case*-step*.png'):
        old.unlink()
    with (out/'emulator.log').open('w') as log:
        subprocess.run([str(runner),str(build/'pokefirered.gba'),str(out/'sea'),str(count),
                        *[symbols[k] for k in ('gPilotCase','gPilotStage','gPilotResult','gPilotKeys','gPilotShot')]],
                       stdout=log,stderr=subprocess.STDOUT,check=True,timeout=max(timeout, count * 10))


if __name__ == '__main__':
    main()
