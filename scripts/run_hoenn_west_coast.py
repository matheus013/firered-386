"""Run the Route 104 round trip in an isolated copy of a cached GBA build."""
import argparse
from pathlib import Path
import subprocess
import sys

from test_hoenn_west_coast import GAME, build_grids, journey

sys.path.insert(0, str(GAME / 'scripts'))
import test_dewford_journey as runner
sys.path.pop(0)


def plan(slateport=False):
    grids = build_grids()
    keys = {(0, 1): 'DOWN', (0, -1): 'UP', (1, 0): 'RIGHT', (-1, 0): 'LEFT'}
    steps = []
    for north in (False, True):
        path = journey(grids, north)
        for (source, surfing, (x, y)), (target, surf, (u, v)) in zip(path, path[1:]):
            if source != target:
                key, mode = ('UP' if north else 'DOWN'), 'MAP'
            else:
                key = keys[u - x, v - y]
                mode = 'SURF' if surf and not surfing else 'POS'
            steps.append((key, mode, grids[target][0]['id'], u, v, int(surf)))
        if not north:
            steps.append(('UP', 'DOOR', 'MAP_HOENN_DEWFORD_TOWN_POKEMON_CENTER_1F', 7, 8, 0))
            steps.append(('DOWN', 'DOOR', 'MAP_HOENN_DEWFORD_TOWN', 2, 11, 0))
            if slateport:
                east = runner.plan()
                if steps[-1][2:] != east[-1][2:] or east[0][2:] != ('MAP_HOENN_DEWFORD_TOWN', 3, 11, 0):
                    raise ValueError('Eastern route no longer starts and ends outside Dewford Center')
                steps.extend(east)
    if slateport:
        if sum(s[1] == 'SURF' for s in steps) != 4 or sum(s[1] == 'DOOR' for s in steps) != 4:
            raise ValueError('Expected four embarks and visits to both Centers')
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path, help='Disposable copy of a compiled coastal fixture')
    parser.add_argument('--slateport', action='store_true', help='Continue through Slateport before returning')
    args = parser.parse_args()
    build = args.build.resolve()
    if runner.ACTIVE or build == GAME or not (build / 'pokefirered.elf').is_file():
        parser.error('Use a disposable compiled fixture and unset DEWFORD_ACTIVE')
    if 'CoastTick' not in (build / 'src/main.c').read_text():
        parser.error('Expected a disposable copy of the coastal fixture')
    runner.OUT = build / ('south-results' if args.slateport else 'west-results')
    runner.OUT.mkdir(exist_ok=True)
    report = runner.OUT / 'results.json'
    report.write_text('{"status":"running"}\n')
    steps = plan(args.slateport)
    shots = runner.instrument(build, steps, ('MAP_HOENN_ROUTE104', 39, 62))
    print(f'Running {len(steps)} inputs with checkpoints {shots}', flush=True)
    with (runner.OUT / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    destination = 'Slateport via Dewford' if args.slateport else 'Dewford'
    runner.run(build, steps, shots, report, expected_shots=28 if args.slateport else 14,
               route=f'Route 104 to {destination} and back')


if __name__ == '__main__':
    main()
