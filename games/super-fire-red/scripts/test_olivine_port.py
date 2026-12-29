"""Exercise the port entrance and ship access in mGBA."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths


def approaches():
    city = 'MAP_JOHTO_OLIVINE_CITY'
    gate = city + '_PORT_INSIDE'
    pier = 'MAP_JOHTO_SS_AQUA_EXTERIOR'
    ship = 'MAP_JOHTO_SS_AQUA_1F_CORRIDOR'
    for number, x in enumerate((5, 8, 11, 14, 17, 20, 23), 1):
        cabin = 'MAP_JOHTO_SS_AQUA_1F_ROOM' + str(number)
        yield [(ship, x, 9), ('DOWN', ship, x, 10), ('DOWN', cabin, 2, 2),
               ('UP', ship, x, 10), ('UP', ship, x, 9)]
    for floor, y, xs in [('2F', 10, range(6, 27, 4)), ('B1F', 2, range(2, 19, 4))]:
        section = 'MAP_JOHTO_SS_AQUA_' + floor
        corridor = section + '_CORRIDOR'
        for number, x in enumerate(xs, 1):
            cabin = section + '_ROOM' + str(number)
            yield [(corridor, x, y + 1), ('UP', cabin, 4, 7),
                   ('DOWN', corridor, x, y + 1)]
    yield [(city, 31, 16), ('UP', gate, 7, 9), ('DOWN', city, 31, 16)]
    yield [(gate, 7, 2), ('UP', pier, 32, 5),
           *(('DOWN', pier, 32, y) for y in range(6, 15)),
           ('DOWN', ship, 19, 2), ('UP', pier, 32, 14),
           *(('UP', pier, 32, y) for y in range(13, 4, -1)),
           ('UP', gate, 7, 2)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / 'olivine-port'
    out.mkdir(exist_ok=True)
    run_paths(build, out, list(approaches()))
