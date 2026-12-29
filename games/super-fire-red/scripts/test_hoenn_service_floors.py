"""Traverse Hoenn Centers, the League escalator and the two new branches."""
import argparse
import json
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths


def routes():
    cases = []
    for p in sorted((driver.GAME / 'data/maps').glob('Hoenn_*Pokemon*1F/map.json')):
        name = json.loads(p.read_bytes())['id']
        start = (name, 2, 7 if 'LEAGUE' in name else 6)
        cases.append([start, ('LEFT', name[:-2] + '2F', 2, 6), ('LEFT', *start)])
    assert len(cases) == 16
    first = 'MAP_HOENN_MOSSDEEP_CITY_GAME_CORNER_1F'
    cases.append([(first, 5, 3), ('UP', first, 5, 2), ('UP', first[:-2] + 'B1F', 4, 8),
                  ('DOWN', first, 5, 2), ('DOWN', first, 5, 3)])
    route = ('MAP_HOENN_ROUTE110', 35, 25)
    lobby = 'MAP_HOENN_NEW_MAUVILLE_ENTRANCE'
    inside = 'MAP_HOENN_NEW_MAUVILLE_INSIDE'
    cases.append([route, ('UP', lobby, 5, 9),
                  *(('UP', lobby, 5, y) for y in range(8, 4, -1)),
                  *(('LEFT', lobby, x, 5) for x in range(4, 0, -1)),
                  ('LEFT', inside, 10, 19), ('DOWN', lobby, 1, 5),
                  *(('RIGHT', lobby, x, 5) for x in range(2, 6)),
                  *(('DOWN', lobby, 5, y) for y in range(6, 10)),
                  ('DOWN', *route)])
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / 'service-floors'
    out.mkdir(exist_ok=True)
    run_paths(build, out, routes())
