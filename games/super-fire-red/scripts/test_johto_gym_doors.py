"""Approach two gym doors from the street, enter and return in a disposable mGBA build."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths


def approaches():
    # Starting directly on the doorstep would hide NPCs blocking the player.
    for city, x, y, inside_x, inside_y in (
        ('MAP_JOHTO_GOLDENROD_CITY', 39, 14, 9, 22),
        ('MAP_JOHTO_MAHOGANY_TOWN', 10, 20, 12, 28),
    ):
        yield [(city, x, y + 1), ('UP', city, x, y),
               ('UP', city + '_GYM', inside_x, inside_y),
               ('DOWN', city, x, y), ('DOWN', city, x, y + 1)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / 'johto-gym-doors'
    out.mkdir(exist_ok=True)
    run_paths(build, out, list(approaches()))
