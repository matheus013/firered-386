"""Check the Lilycove return line, original Slateport service and cancellation."""
from pathlib import Path
from unittest.mock import patch
import argparse
import test_dewford_journey as driver
from test_victory_road import run_paths

INPUT = """
    if (gPilotCase <= 5 && sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 300)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 20) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 110) gPilotKeys = gPilotCase == 2 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames == 210) gPilotShot = 21;
        if (sCoastFrames == 240) gPilotKeys = gPilotCase == 1 ? A_BUTTON : B_BUTTON;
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
    out = build/'return-line'
    out.mkdir(exist_ok=True)
    port = 'MAP_HOENN_LILYCOVE_CITY_HARBOR'
    origin = port, 8, 11
    cancel = [origin, ('DOWN', port, 8, 12)]
    paths = [[origin, ('UP', 'MAP_JOHTO_OLIVINE_CITY', 32, 46), ('DOWN', 'MAP_JOHTO_OLIVINE_CITY', 32, 47)],
             [origin, ('UP', 'MAP_HOENN_SLATEPORT_CITY_HARBOR', 8, 11)],
             cancel, cancel, cancel]
    city = 'MAP_HOENN_LILYCOVE_CITY'
    paths.append([(city, 34, 33), ('RIGHT', city, 35, 33), ('UP', city, 35, 32),
                  ('DOWN', city, 35, 33), ('LEFT', city, 34, 33)])
    anchor = '    if (arrived && field && surf == step->surfing)'
    keys = INPUT
    hook = driver.replace_once(driver.HOOK,anchor,keys+anchor)
    hook = hook.replace('    if (arrived && field && surf == step->surfing)', '''
    if (!field && sCoastFrames > 300 && sCoastFrames < 1800)
    {
        gPilotKeys = sCoastFrames % 18 == 0 ? A_BUTTON : 0;
        return;
    }
    if (arrived && field && surf == step->surfing)''')
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    VarSet(VAR_0x40FC, gPilotCase == 4 ? 2 : 4);
    if (gPilotCase != 5) FlagSet(FLAG_SYS_GAME_CLEAR);
    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)


if __name__ == '__main__':
    main()
