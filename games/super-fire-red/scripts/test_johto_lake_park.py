"""Check both approaches to the National Park gate and the Lake of Rage seam."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / 'lakepark97'
    out.mkdir(exist_ok=True)
    gate = 'MAP_JOHTO_GATE_NATIONAL_PARK'
    run_paths(build, out, [
        [('MAP_JOHTO_ROUTE43', 12, 0), ('UP', 'MAP_JOHTO_LAKE_OF_RAGE', 28, 46),
         ('DOWN', 'MAP_JOHTO_ROUTE43', 12, 0)],
        [('MAP_JOHTO_ROUTE35', 17, 6), ('UP', gate, 7, 13),
         ('DOWN', 'MAP_JOHTO_ROUTE35', 17, 6)],
        [('MAP_JOHTO_ROUTE36', 17, 20), ('LEFT', gate, 48, 7),
         ('RIGHT', 'MAP_JOHTO_ROUTE36', 17, 20)],
    ])
