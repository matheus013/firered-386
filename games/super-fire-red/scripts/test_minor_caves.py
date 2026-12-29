"""Check both Hoenn caves and the three Cliff Edge entrances in mGBA."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

def paths(baseline):
    land = ('MAP_HOENN_ROUTE103', 45, 7)
    sea = ('MAP_HOENN_ROUTE120', 19, 24, 1)
    a = 'MAP_HOENN_ALTERING_CAVE'
    s = 'MAP_HOENN_SCORCHED_SLAB'
    cliff = 'MAP_JOHTO_CLIFF_EDGE_CAVE'
    route = 'MAP_JOHTO_ROUTE47'
    ledges = [(29, 10, 11), (34, 34, 11), (48, 24, 28)]
    if baseline:
        return [[land], [sea]] + [[(route, 85, y)] for y, _, _ in ledges]
    return [
        [land, ('UP', a, 18, 22), ('UP', a, 18, 21), ('UP', a, 18, 20),
         ('DOWN', a, 18, 21), ('DOWN', a, 18, 22), ('DOWN', *land)],
        [sea, ('UP', s, 7, 16, 1), ('UP', s, 7, 15, 1), ('UP', s, 7, 14, 1),
         ('DOWN', s, 7, 15, 1), ('DOWN', 'MAP_HOENN_ROUTE120', 19, 23, 1),
         ('DOWN', *sea)],
    ] + [
        [(route, 85, y), ('UP', cliff, x, entry), ('UP', cliff, x, entry-1),
         ('DOWN', cliff, x, entry), ('DOWN', route, 85, y)]
        for y, x, entry in ledges
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('minor-pre' if args.baseline else 'minor-doors')
    out.mkdir(exist_ok=True)
    run_paths(build, out, paths(args.baseline))
