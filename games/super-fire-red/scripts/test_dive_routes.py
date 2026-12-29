"""Exercise three dive connections and resurface at the original coordinates."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
import test_victory_road as routes
from test_sea_routes import run_cases

SITES = [(105, 24, 51), (125, 70, 20), (129, 40, 11)]


def run_dive_cases(build, out, count, timeout):
    p = build / 'src/main.c'
    src = p.read_text().replace('DPAD_A,', 'A_BUTTON,').replace('DPAD_B,', 'B_BUTTON,')
    marker = 'if (step->surfing && !surf)'
    src = driver.replace_once(src, marker, '''if (step->keys == A_BUTTON || step->keys == B_BUTTON)
        gPilotKeys = field && sCoastFrames % 30 == 1 ? step->keys : 0;
    else if (step->surfing && !surf)''')
    p.write_text(src)
    run_cases(build, out, count, timeout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build / 'dive_routes'
    out.mkdir(exist_ok=True)
    paths = []
    for route, x, y in SITES:
        start = (f'MAP_HOENN_ROUTE{route}', x, y, 1)
        paths.append([start, ('A', f'MAP_HOENN_UNDERWATER_ROUTE{route}', x, y, 0), ('B', *start)])
    with patch.object(routes, 'run_cases', run_dive_cases):
        routes.run_paths(build, out, paths)


if __name__ == '__main__':
    main()

