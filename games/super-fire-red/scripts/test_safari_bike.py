"""Compare travel on Safari rails and the northern slope on a disposable mGBA build."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_safari import SOUTH
from test_victory_road import run_paths

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('bike-pre' if args.baseline else 'bike-post')
    out.mkdir(exist_ok=True)
    north = SOUTH.replace('SOUTH', 'NORTH')
    paths = [[(SOUTH, 16, 7)] + [('RIGHT', SOUTH, x, 7) for x in range(17, 21)],
             [(north, 22, 24)] + [('UP', north, 22, y) for y in range(23, 19, -1)]]
    marker = '        if (++sCoastIdle < 30) return;'
    check = """
        if (!!TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE) !=
            (map == MAP_NUM(MAP_HOENN_SAFARI_ZONE_SOUTH) ? x >= 17 : y <= 23 && y >= 21))
            gPilotResult[7] = 12;
"""
    hook = driver.HOOK if args.baseline else driver.replace_once(driver.HOOK, marker, marker+check)
    with patch.object(driver, 'HOOK', hook):
        run_paths(build, out, paths)
