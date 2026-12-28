"""mGBA checks for the Petalburg, Fortree and Lavaridge gyms. Pass a disposable compiled game copy."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

def walk(path, directions):
    _, current, x, y = path[-1]
    for key in directions:
        direction, dx, dy = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                             'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}[key]
        x += dx
        y += dy
        path.append((direction, current, x, y))



def paths(baseline):
    petal = ('MAP_HOENN_PETALBURG_CITY', 15, 9)
    fort = ('MAP_HOENN_FORTREE_CITY', 22, 12)
    lava = ('MAP_HOENN_LAVARIDGE_TOWN', 5, 16)
    if baseline:
        return [[petal], [fort], [lava]]
    cases = []
    path = [petal, ('UP', 'MAP_HOENN_PETALBURG_CITY_GYM', 4, 111)]
    walk(path, 'UUUUULLL')
    path.append(('UP', 'MAP_HOENN_PETALBURG_CITY_GYM', 7, 85))
    walk(path, 'UUUUU')
    path.append(('UP', 'MAP_HOENN_PETALBURG_CITY_GYM', 1, 59))
    walk(path, 'UUUUU')
    path.append(('UP', 'MAP_HOENN_PETALBURG_CITY_GYM', 7, 20))
    walk(path, 'UUUUU')
    path.append(('UP', 'MAP_HOENN_PETALBURG_CITY_GYM', 1, 7))
    walk(path, 'UUURRUR')
    assert path[-1][2:] == (4, 3)
    walk(path, 'DDDDLL')
    path.append(('DOWN', 'MAP_HOENN_PETALBURG_CITY_GYM', 7, 15))
    walk(path, 'DDDDD')
    path.append(('DOWN', 'MAP_HOENN_PETALBURG_CITY_GYM', 1, 54))
    walk(path, 'DDDDD')
    path.append(('DOWN', 'MAP_HOENN_PETALBURG_CITY_GYM', 7, 80))
    walk(path, 'DDDDD')
    path.append(('DOWN', 'MAP_HOENN_PETALBURG_CITY_GYM', 1, 106))
    walk(path, 'DDDRDDRR')
    path.append(('DOWN', *petal))
    cases.append(path)

    path = [fort, ('UP', 'MAP_HOENN_FORTREE_CITY_GYM', 15, 24)]
    walk(path, 'UULLLLLLLLLLLUUUUUURRRUUUURRUUULLUULLUUURRRRRRRRRUR')
    assert path[-1][2:] == (15, 3)
    walk(path, 'DD')
    path.append(('DOWN', 'MAP_HOENN_FORTREE_CITY_GYM', 15, 7))
    walk(path, 'DDDD')
    path.append(('DOWN', 'MAP_HOENN_FORTREE_CITY_GYM', 15, 13))
    walk(path, 'DDD')
    path.append(('DOWN', 'MAP_HOENN_FORTREE_CITY_GYM', 15, 18))
    walk(path, 'DDDDDD')
    path.append(('DOWN', *fort))
    cases.append(path)

    path = [lava, ('UP', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 13, 18)]
    walk(path, 'UULLLLUUUUUUU')
    path.append(('LEFT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_B1F', 8, 9))
    walk(path, 'DDDDDDDDLLLLLUUUL')
    path.append(('LEFT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 1, 14))
    walk(path, 'UUUUR')
    path.append(('RIGHT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_B1F', 3, 10))
    walk(path, 'UUU')
    path.append(('UP', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 3, 6))
    walk(path, 'UUUUR')
    path.append(('RIGHT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_B1F', 5, 2))
    walk(path, 'R')
    path.append(('RIGHT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 7, 2))
    walk(path, 'DDDRRD')
    path.append(('RIGHT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_B1F', 10, 6))
    walk(path, 'DDD')
    path.append(('DOWN', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_B1F', 10, 11))
    walk(path, 'DR')
    path.append(('RIGHT', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 12, 12))
    walk(path, 'UUR')
    assert path[-1][2:] == (13, 10)
    walk(path, 'DD')
    path.append(('DOWN', 'MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 13, 14))
    walk(path, 'DDDD')
    path.append(('DOWN', *lava))
    cases.append(path)

    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'western-gyms'
    out.mkdir(exist_ok=True)
    run_paths(build, out, paths(args.baseline), baseline=args.baseline)


if __name__ == '__main__':
    main()
