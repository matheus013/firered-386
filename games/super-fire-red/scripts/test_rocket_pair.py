"""Check both Radio Tower grunts refuse a party with only one usable member."""
from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

EAST = 'MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_5F'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'rocket-pair'
    out.mkdir(exist_ok=True)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP, '    WarpIntoMap();', """
    WarpIntoMap();
    VarSet(VAR_0x402D, 3);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""")
    setup = driver.replace_once(setup, '        EXTRA_FLAGS', """
        EXTRA_FLAGS
        if (gPilotCase == 1)
            FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
""")
    hook = '#include "battle_setup.h"\n#include "event_data.h"\n#include "constants/opponents.h"\n'
    marker = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, marker, """
    if (sCoastIndex == sStops[gPilotCase-1] + 1 && sCoastFrames < 360)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 30) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180)
        {
            if (field) gPilotResult[7] = 9;
            gPilotShot = 21;
        }
        if (sCoastFrames > 210 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
""" + marker)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, """
            if (FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT)) != (gPilotCase == 2)
                || FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN)))
                gPilotResult[7] = 10;
""" + marker)
    with patch.object(driver, 'SETUP', setup), patch.object(driver, 'HOOK', hook):
        run_paths(build, out, [[(EAST,26,5), ('DOWN',EAST,26,5), ('RIGHT',EAST,27,5)],
                               [(EAST,28,9), ('RIGHT',EAST,28,9), ('UP',EAST,28,8)]])
    for case in (1, 2):
        assert (out/f'sea-case{case}-step20.png').stat().st_size


if __name__ == '__main__':
    main()
