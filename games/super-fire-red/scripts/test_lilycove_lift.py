"""Walk up to Lilycove lift, select each destination or cancel, walk away."""
from pathlib import Path
import argparse
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_landmarks import SHOP
from test_victory_road import run_paths

MENU = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 2 && sCoastFrames <= 160)
    {
        if (sCoastFrames == 1) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 45) gPilotShot = 21;
        if (sCoastFrames >= 60 && sCoastFrames < 60 + (gPilotCase - 1) * 12
            && sCoastFrames % 12 == 0 && gPilotCase <= 5)
            gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 130)
            gPilotKeys = gPilotCase == 6 ? B_BUTTON : A_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'lift'
    out.mkdir(exist_ok=True)
    paths = []
    for origin, dest in [(1,5),(5,4),(4,3),(3,2),(2,1),(1,1)]:
        start = SHOP+str(origin)+'F'
        end = start if args.baseline else SHOP+str(dest)+'F'
        paths.append([(start,2,3),('UP',start,2,2),('UP',end,2,2),('DOWN',end,2,3)])
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, MENU + anchor)
    with patch.object(driver, 'HOOK', hook):
        run_paths(build,out,paths[:1] if args.baseline else paths,args.baseline)


if __name__ == '__main__':
    main()
