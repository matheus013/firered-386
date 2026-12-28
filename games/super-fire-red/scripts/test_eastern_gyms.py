"""mGBA checks for the two eastern gyms. Pass a disposable compiled game copy."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

MOSS = 'MAP_HOENN_MOSSDEEP_CITY'
SOOT = 'MAP_HOENN_SOOTOPOLIS_CITY'
GYM = MOSS + '_GYM'
ICE = SOOT + '_GYM_1F'
BASE = SOOT + '_GYM_B1F'


def walk(path, directions):
    _, current, x, y = path[-1]
    for key in directions:
        direction, dx, dy = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                             'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}[key]
        x += dx
        y += dy
        path.append((direction, current, x, y))


def paths(baseline):
    moss = (MOSS, 38, 10)
    soot = (SOOT, 31, 33)
    if baseline:
        return [[moss], [soot]]
    cases = [[moss, ('UP', GYM, 6, 35), ('DOWN', *moss)],
             [soot, ('UP', ICE, 8, 25), ('DOWN', *soot)]]
    solve = [soot, ('UP', ICE, 8, 25)]
    walk(solve, 'UUUUU' + 'ULURRUL' + 'UU' + 'URRRUULLDLLDLLUURRR' + 'UU'
         + 'ULLULDLLUUURDRRURDRDRDRUURDRDRUUULLLLL' + 'UUU')
    cases.append(solve)
    fall = [soot, ('UP', ICE, 8, 25)]
    walk(fall, 'UUUUUUL')
    fall.append(('RIGHT', BASE, 8, 19))
    cases.append(fall)
    cases.append([(ICE, 10, 22), ('RIGHT', BASE, 11, 22), ('LEFT', BASE, 10, 22), ('RIGHT', ICE, 11, 22)])
    cases.append([(GYM, 3, 29), ('UP', GYM, 1, 23), ('UP', GYM, 1, 22), ('DOWN', GYM, 3, 28)])
    cases.append([(GYM, 11, 4), ('UP', GYM, 11, 35), ('UP', GYM, 11, 34), ('DOWN', GYM, 11, 3)])
    cases.append([(GYM, 13, 33), ('UP', GYM, 21, 10), ('UP', GYM, 21, 9), ('DOWN', GYM, 13, 32)])
    portals = [moss, ('UP', GYM, 6, 35)]
    walk(portals, 'UUUULLLLLD')
    portals.append(('DOWN', GYM, 20, 24))
    walk(portals, 'RUURRU')
    portals.append(('UP', GYM, 9, 18))
    walk(portals, 'L')
    portals.append(('LEFT', GYM, 8, 12))
    walk(portals, 'UUULUUUUUL')
    assert portals[-1][2:] == (6, 4)
    walk(portals, 'DDDDDRRDD')
    portals.append(('DOWN', GYM, 7, 18))
    walk(portals, 'R')
    portals.append(('RIGHT', GYM, 23, 20))
    walk(portals, 'DDDDLL')
    portals.append(('LEFT', GYM, 1, 33))
    walk(portals, 'UURRDDDDRRR')
    portals.append(('DOWN', *moss))
    cases.append(portals)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'eastern-gyms'
    out.mkdir(exist_ok=True)
    run_paths(build, out, paths(args.baseline), baseline=args.baseline)


if __name__ == '__main__':
    main()
