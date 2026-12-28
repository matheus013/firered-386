"""Check the Route 30 notice and Birch briefing in isolated mGBA runs."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

KEYS = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 490)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 150 && field) gPilotResult[7] = 4;
        if (sCoastFrames == 150) gPilotShot = 21;
        if (sCoastFrames >= 175 && sCoastFrames % 16 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'guidance'
    out.mkdir(exist_ok=True)
    paths = [[pos, ('UP',*pos)] for pos in [('MAP_JOHTO_ROUTE30',32,5),('MAP_HOENN_ROUTE101',7,15)]]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "field_message_box.h"\n' + driver.replace_once(driver.HOOK,anchor,KEYS+anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    FlagClear(FLAG_HIDE_HOENN_ROUTE101_RESCUE);
    VarSet(VAR_HOENN_STORY, 1);
    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)


if __name__ == '__main__':
    main()
