"""Check both tidal branches, Terra Cave and underwater Route 127 in mGBA."""
from pathlib import Path
from unittest.mock import patch
import argparse
import sys


def paths():
    from test_hoenn_mountains import journey
    for names in [
        ['TerraCave_Entrance', 'TerraCave_End'],
        ['ShoalCave_LowTideEntranceRoom', 'ShoalCave_HighTideEntranceRoom', 'ShoalCave_HighTideInnerRoom'],
        ['ShoalCave_LowTideEntranceRoom', 'ShoalCave_LowTideInnerRoom', 'ShoalCave_LowTideStairsRoom'],
        ['ShoalCave_LowTideEntranceRoom', 'ShoalCave_LowTideInnerRoom',
         'ShoalCave_LowTideLowerRoom', 'ShoalCave_LowTideIceRoom'],
    ]:
        rooms = ['Route113' if names[0].startswith('Terra') else 'Route125', *names]
        yield journey(rooms + rooms[-2::-1])


def marine(_):
    route = 'MAP_HOENN_ROUTE127'
    seabed = 'MAP_HOENN_UNDERWATER_ROUTE127'
    underwater = 'MAP_HOENN_UNDERWATER_MARINE_CAVE'
    cave = 'MAP_HOENN_MARINE_CAVE_ENTRANCE'
    end = 'MAP_HOENN_MARINE_CAVE_END'
    steps = [
        ('A', 'MAP', seabed, 27, 15, 0),
        ('UP', 'MAP', underwater, 10, 14, 0),
        ('UP', 'POS', underwater, 10, 13, 0),
        ('B', 'MAP', cave, 10, 13, 1),
        *(('UP', 'POS', cave, 10, y, int(y >= 6)) for y in range(12, 2, -1)),
        ('UP', 'MAP', end, 10, 14, 0),
        ('DOWN', 'MAP', cave, 10, 3, 0),
        *(('DOWN', 'POS', cave, 10, y, int(y >= 6)) for y in range(4, 14)),
        ('A', 'MAP', underwater, 10, 13, 0),
        ('DOWN', 'POS', underwater, 10, 14, 0),
        ('DOWN', 'MAP', seabed, 27, 15, 0),
        ('B', 'MAP', route, 27, 15, 1),
    ]
    return (route, 27, 15), steps


if __name__ == '__main__':
    import test_dewford_journey as driver
    import test_sootopolis_dive as dive
    from test_victory_road import run_paths
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--marine', action='store_true', help='Run the Marine Cave dive instead of dry routes')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    if args.marine:
        with patch.object(sys, 'argv', [sys.argv[0], str(build)]), patch.object(dive, 'journey', marine):
            dive.main()
    else:
        out = build / 'shoal'
        out.mkdir(exist_ok=True)
        run_paths(build, out, list(paths()), checkpoints=True, timeout=300)

