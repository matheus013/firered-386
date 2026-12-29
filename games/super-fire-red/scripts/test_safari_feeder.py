"""Activate a Hoenn feeder with A and check expiration and Safari reset in mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_safari import SOUTH
from test_victory_road import run_paths

CHECK = """
    if (arrived && sCoastIndex == 1 && sCoastFrames < 250)
    {
        if (sCoastFrames == 110) gPilotShot = 8;
        if (sCoastFrames == 205) gPilotShot = 9;
        if (sCoastFrames == 45 || sCoastFrames == 130 || sCoastFrames == 215)
            gPilotKeys = A_BUTTON;
        return;
    }
    if (arrived && field && sCoastIndex == 1)
    {
        int i;
        if (!HoennSafariFeederActive()) gPilotResult[7] = 12;
        for (i = 0; i < 99; i++) SafariZoneTakeStep();
        if (!HoennSafariFeederActive()) gPilotResult[7] = 13;
        SafariZoneTakeStep();
        if (HoennSafariFeederActive()) gPilotResult[7] = 14;
        FillHoennSafariFeeder();
        ExitSafariMode();
        EnterSafariMode();
        if (HoennSafariFeederActive()) gPilotResult[7] = 15;
        sCoastIdle = 30;
    }
"""

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build/'feeder'
    out.mkdir(exist_ok=True)
    marker = '    if (sCoastFrames > 1800)'
    hook = '#include "safari_zone.h"\nvoid FillHoennSafariFeeder(void);\n' + driver.replace_once(driver.HOOK, marker, CHECK+marker)
    setup = '#include "game_settings.h"\n'+driver.SETUP.replace(
        'VarSet(VAR_REPEL_STEP_COUNT, 60000);',
        'GameSettings_SetLanguage(GAME_LANGUAGE_PTBR); gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[(SOUTH, 24, 32), ('UP', SOUTH, 24, 31)]])
