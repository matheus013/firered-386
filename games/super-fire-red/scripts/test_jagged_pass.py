"""Exercise Jagged Pass and both hideout entrances in disposable mGBA builds."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

PEAK = 'MAP_HOENN_MT_CHIMNEY'
ROAD = 'MAP_HOENN_ROUTE112'
PASS = 'MAP_HOENN_JAGGED_PASS'
CITY = 'MAP_HOENN_LILYCOVE_CITY'
AQUA = 'MAP_HOENN_AQUA_HIDEOUT_1F'
MAGMA = 'MAP_HOENN_MAGMA_HIDEOUT_1F'


def descent():
    path = [(PEAK, 20, 41), ('DOWN', PASS, 13, 5)]
    keys = {'R': ('RIGHT',1,0), 'L': ('LEFT',-1,0), 'U': ('UP',0,-1), 'D': ('DOWN',0,1)}
    for trail in ['RDDDRRRRDDRRRDDDDDRDDDDLLLLLL', 'RRRRRDDDDDDDDDLDLLLLLLLLLLLDDDDRRRRRDDDDDDD']:
        for letter in trail:
            _, _, x, y = path[-1]
            key, dx, dy = keys[letter]
            path.append((key, PASS, x+dx, y+dy))
        if path[-1][2:] == (16,19):
            path.append(('UP', MAGMA, 10, 34))
            path.extend(('UP', MAGMA, 10, y) for y in range(33,22,-1))
            path.extend(('DOWN', MAGMA, 10, y) for y in range(24,35))
            path.append(('DOWN', PASS, 16, 19))
    path.append(('DOWN', ROAD, 6, 47))
    return path

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('pass-pre' if args.baseline else 'pass-post')
    out.mkdir(exist_ok=True)
    paths = [[(PEAK,20,41)], [(ROAD,6,47)], [(CITY,70,6,1)]]
    if not args.baseline:
        paths = [
            [(PEAK,20+i,41), ('DOWN',PASS,13+i,5), ('UP',PEAK,20+i,41)] for i in range(2)
        ] + [
            [(ROAD,6+i,47), ('UP',PASS,14+i,40), ('DOWN',ROAD,6+i,47)] for i in range(2)
        ] + [
            [(PASS,16,19), ('UP',MAGMA,10,34), ('DOWN',PASS,16,19)],
            [(CITY,70,6,1), ('UP',AQUA,13,27,1), ('UP',AQUA,13,26,1),
             ('DOWN',CITY,70,5,1), ('DOWN',CITY,70,6,1)],
            descent(),
            [(CITY,70,6,1)] + [('UP',AQUA,13,y,int(y>=13)) for y in range(27,11,-1)],
        ]
    run_paths(build, out, paths)

