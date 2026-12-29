"""Photograph unbound MB_WARP_DOOR cells and probe their current behavior on mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

# Order matches docs/DOOR_REVIEW.md. Update the inventory when a door is opened.
CELLS = [
    ('MAP_JOHTO_ROUTE34', 23, 50),
    ('MAP_JOHTO_ECRUTEAK_CITY', 57, 25),
    ('MAP_JOHTO_ROUTE38', 34, 41),
    *(('MAP_JOHTO_OLIVINE_CITY', x, 15) for x in (2, 6, 10, 27, 31, 35)),
    *(('MAP_JOHTO_GOLDENROD_CITY_BILLS_HOUSE', x, 3) for x in (3, 10)),
    ('MAP_JOHTO_TRAINER_HILL_ENTRANCE', 17, 8),
    ('MAP_JOHTO_TRAINER_HILL_ROOF', 15, 5),
    *((f'MAP_HOENN_{town}_BATTLE_TENT_LOBBY', 6, 1)
      for town in ('FALLARBOR_TOWN', 'VERDANTURF_TOWN', 'SLATEPORT_CITY')),
]

INPUT = """
    if (sCoastIndex == sStops[gPilotCase-1] + 1 && sCoastFrames <= 240)
    {
        if (sCoastFrames <= 24) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 50) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 220)
        {
            gPilotShot = 21;
            if (!field || !arrived) gPilotResult[7] = 5;
        }
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build/'unbound-doors'
    out.mkdir(exist_ok=True)
    paths = []
    for name, x, y in CELLS:
        start = (name, x, y + 1)
        if name.endswith('_ECRUTEAK_CITY'):
            lobby = 'MAP_JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY'
            paths.append([start, ('UP', lobby, 6, 9), ('DOWN', *start)])
        elif name.endswith('_OLIVINE_CITY') and x == 31:
            paths.append([start, ('UP', 'MAP_JOHTO_OLIVINE_CITY_PORT_INSIDE', 7, 9), ('DOWN', *start)])
        elif name.endswith('_TRAINER_HILL_ROOF'):
            paths.append([start, ('UP', 'MAP_JOHTO_TRAINER_HILL_ENTRANCE', 17, 9)])
        elif name.endswith('_BATTLE_TENT_LOBBY'):
            paths.append([start, ('UP', name, x, y), ('DOWN', *start)])
        else:
            paths.append([start, ('UP', *start)])
    anchor = '    if (arrived && field && surf == step->surfing)'
    with patch.object(driver, 'HOOK', driver.replace_once(driver.HOOK, anchor, INPUT + anchor)):
        run_paths(build, out, paths)
    print('Confirmed', len(paths), 'cells, including the port, the lobby, the one-way lift and three walkable tent tiles')


if __name__ == '__main__':
    main()
