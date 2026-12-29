"""Break a rock using Rock Smash in each Hoenn Safari rocky habitat."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_safari import SOUTH
from test_victory_road import run_paths

CHECK = """
    if (sCoastIndex % 3 == 2)
    {
        if (sCoastFrames == 120) gPilotShot = 8;
        if (!field || sCoastFrames < 500) gPilotKeys = sCoastFrames % 15 == 1 ? A_BUTTON : 0;
        if (sCoastFrames < 500) return;
    }
"""
BATTLE = """
    if (gMain.inBattle)
    {
        if (!(gBattleTypeFlags & BATTLE_TYPE_SAFARI)) gPilotResult[7] = 20;
        gPilotResult[9] = 1;
        if (sCoastFrames++ == 760) gPilotShot = 10;
        gPilotKeys = sCoastFrames % 8 < 3 ?
            (gBattlescriptCurrInstr && *gBattlescriptCurrInstr == 0xF3 ? B_BUTTON : A_BUTTON) : 0;
        return;
    }
"""
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build/'rocks'
    out.mkdir(exist_ok=True)
    marker = '    if (sCoastFrames > 1800)'
    hook = driver.replace_once(driver.HOOK, marker, CHECK+marker.replace('1800', '8000'))
    hook = driver.replace_once(hook, '    if (gMain.callback1 != CB1_Overworld) return;',
                               BATTLE+'    if (gMain.callback1 != CB1_Overworld) return;')
    setup = '#include "game_settings.h"\n'+driver.SETUP.replace(
        'VarSet(VAR_REPEL_STEP_COUNT, 60000);',
        'GameSettings_SetLanguage(GAME_LANGUAGE_PTBR); gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;')
    setup = setup.replace('MOVE_SURF', 'MOVE_ROCK_SMASH').replace('FLAG_BADGE05_GET', 'FLAG_BADGE06_GET')
    north = SOUTH.replace('SOUTH','NORTH')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[(area, x, y+2), ('UP', area, x, y+1), ('UP', area, x, y)]
                              for area, x, y in [(north, 25, 10), (north+'EAST', 11, 11)]])
    results = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    for case, raw in results:
        if bytes.fromhex(raw)[9] != 1:
            raise AssertionError(f'No Safari battle after Rock Smash in case {case}')
