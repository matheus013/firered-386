"""Check the two information desks in Lilycove and compare stationery counters."""
from pathlib import Path
from unittest.mock import patch
import argparse
import test_dewford_journey as driver
from test_hoenn_landmarks import SHOP
from test_victory_road import run_paths

TALK = """
    if (sCoastIndex == sStops[gPilotCase-1]+1 && sCoastFrames <= 380)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 145)
        {
            if (CHECK_DESK && field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames >= 160 && sCoastFrames % 18 == 0) gPilotKeys = B_BUTTON;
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
    out = build/'directory'
    out.mkdir(exist_ok=True)
    paths = [[(SHOP+'1F',x,4),('DOWN',SHOP+'1F',x,5)] for x in (8,10)]
    paths += [[(SHOP+'5F',x,4)] for x in (8,16)]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK,anchor,TALK.replace('CHECK_DESK','0' if args.baseline else '1')+anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)


if __name__ == '__main__':
    main()
