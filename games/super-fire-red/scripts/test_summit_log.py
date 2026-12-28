"""Talk twice to the summit guide and verify the log and movement."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

KEYS = """
    if (sCoastIndex == 1 && sCoastFrames <= 480)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_RIGHT;
        if (sCoastFrames == 25 || sCoastFrames == 250) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 170 || sCoastFrames == 410)
        {
            if (CHECK_LOG) gPilotResult[7] = 4;
            gPilotShot = sCoastFrames == 170 ? 21 : 22;
        }
        if (((sCoastFrames >= 180 && sCoastFrames < 240) || sCoastFrames >= 420)
            && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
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
    out = build/'summit'
    out.mkdir(exist_ok=True)
    top = 'MAP_HOENN_SKY_PILLAR_TOP'
    anchor = '    if (arrived && field && surf == step->surfing)'
    keys = KEYS.replace('CHECK_LOG', '0' if args.baseline else 'field || VarGet(VAR_SKY_PILLAR_LOG) != 1')
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK,anchor,keys+anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,[[(top,14,7),('DOWN',top,14,8)]])


if __name__ == '__main__':
    main()
