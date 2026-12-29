"""Take both regional ferries out of Vermilion and back, plus cancellation and gates."""
from pathlib import Path
from unittest.mock import patch
import argparse
import test_dewford_journey as driver
from test_victory_road import run_paths

INPUT = """
    // Turn towards the return sailor after landing. Littleroot needs one step west.
    if (((gPilotCase == 1 && sCoastIndex == sStops[0] + 3)
         || (gPilotCase == 2 && sCoastIndex == sStops[1] + 2)) && sCoastFrames <= 300)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 20 || sCoastFrames == 240) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180) gPilotShot = 22;
        return;
    }
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 300)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_LEFT;
        if (sCoastFrames == 20) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180) gPilotShot = 21;
        if (sCoastFrames == 200 && (gPilotCase == 2 || gPilotCase == 4))
            gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 220 && gPilotCase == 4) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 240) gPilotKeys = gPilotCase == 3 ? B_BUTTON : A_BUTTON;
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
    out = build/'ferry'
    out.mkdir(exist_ok=True)
    origin = 'MAP_VERMILION_CITY',23,30
    cancel = [origin,('DOWN','MAP_VERMILION_CITY',23,31)]
    paths = [[origin,('LEFT','MAP_HOENN_LITTLEROOT_TOWN',11,14)],
             [origin,('LEFT','MAP_JOHTO_NEW_BARK_TOWN',24,13)],cancel,cancel,cancel]
    if not args.baseline:
        paths[0].append(('LEFT', 'MAP_HOENN_LITTLEROOT_TOWN', 10, 14))
        for route in paths[:2]:
            route.extend([('UP', 'MAP_VERMILION_CITY', 23, 32),
                          ('UP', 'MAP_VERMILION_CITY', 23, 31)])
    anchor = '    if (arrived && field && surf == step->surfing)'
    keys = INPUT
    if args.baseline:
        keys = keys.replace('sCoastFrames == 20)', 'sCoastFrames == 20 || sCoastFrames == 85 || sCoastFrames == 130 || sCoastFrames == 170)').replace('sCoastFrames == 180','sCoastFrames == 230')
    hook = driver.replace_once(driver.HOOK,anchor,keys+anchor)
    hook = hook.replace('    if (arrived && field && surf == step->surfing)', '''
    if (!field && sCoastFrames > 300 && sCoastFrames < 1800)
    {
        gPilotKeys = sCoastFrames % 18 == 0 ? A_BUTTON : 0;
        return;
    }
    if (arrived && field && surf == step->surfing)''')
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    if (gPilotCase != 5) FlagSet(FLAG_SYS_GAME_CLEAR);
    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths[:1] if args.baseline else paths)


if __name__ == '__main__':
    main()
