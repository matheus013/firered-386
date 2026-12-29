"""Walk both directions through Fiery Path in one continuous mGBA run."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_fiery_path import HOUSE, ROUTE
from test_victory_road import run_paths


def journey():
    steps = [(ROUTE, 11, 37), ('UP', HOUSE, 26, 36)]
    x, y = 26, 36
    segments = [('UP', 0, -1, 15), ('LEFT', -1, 0, 6),
                ('UP', 0, -1, 17), ('RIGHT', 1, 0, 6)]
    opposite = {'UP': 'DOWN', 'LEFT': 'RIGHT', 'RIGHT': 'LEFT'}
    for outbound in (True, False):
        for key, dx, dy, count in (segments if outbound else reversed(segments)):
            if not outbound:
                key, dx, dy = opposite[key], -dx, -dy
            for _ in range(count):
                x += dx
                y += dy
                steps.append((key, HOUSE, x, y))
        if outbound:
            assert (x, y) == (26, 4)
            steps.extend([('DOWN', ROUTE, 22, 11), ('UP', HOUSE, x, y)])
    assert (x, y) == (26, 36)
    steps.append(('DOWN', ROUTE, 11, 37))
    return steps


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'fiery-walk'
    out.mkdir(exist_ok=True)
    path = journey()
    print(len(path)-1, 'directional inputs')
    run_paths(build, out, [path])
