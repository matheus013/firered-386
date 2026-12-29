"""Pay the Fuchsia admission, catch a wild Pokémon and retire using the menu."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_safari import DIR
from test_johto_safari_capture import BATTLE
from test_safari_guides import DESK
from test_sea_routes import run_cases


def route():
    habitat = 'MAP_SAFARI_ZONE_CENTER'
    x, y = 26, 30
    steps = [('UP', 'MAP', habitat, x, y, 0)]
    for token in ('U2 L4' + ' L4 R4' * 20).split():
        key, dx, dy = DIR[token[0]]
        for _ in range(int(token[1:])):
            x, y = x + dx, y + dy
            steps.append((key, 'POS', habitat, x, y, 0))
    return steps


ADMIT = """
    if (sCoastIndex == 1)
    {
        if (!arrived || !field)
        {
            if (sCoastFrames < 20) gPilotKeys = DPAD_UP;
            if (sCoastFrames > 50 && sCoastFrames % 50 == 0) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 160) gPilotShot = 21;
            return;
        }
        if (!GetSafariZoneFlag() || gNumSafariBalls != 30 || gSafariZoneStepCounter != 600
            || GetMoney(&gSaveBlock1Ptr->money) != 0)
            gPilotResult[7] = 9;
        gPilotResult[16] = 1;
    }
    if (gPilotResult[17])
    {
        if (group == MAP_GROUP(MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE)
            && map == MAP_NUM(MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE) && field && x == 4 && y == 4)
            gPilotKeys = DPAD_DOWN;
        else if (group == MAP_GROUP(MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE)
            && map == MAP_NUM(MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE) && field && x == 4 && y == 5)
        {
            if (GetSafariZoneFlag() || gNumSafariBalls || gSafariZoneStepCounter
                || GetMoney(&gSaveBlock1Ptr->money) != 0 || gPlayerPartyCount != 2)
                gPilotResult[7] = 10;
            gPilotResult[18] = 1;
            gPilotShot = 54;
            gPilotStage = 3;
        }
        else if (sCoastFrames == 2) gPilotKeys = START_BUTTON;
        else if (sCoastFrames == 45 || (sCoastFrames > 95 && sCoastFrames % 8 == 0))
            gPilotKeys = A_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'kanto-safari-capture'
    out.mkdir(exist_ok=True)
    setup = '#include "game_settings.h"\n#include "money.h"\n' + driver.replace_once(
        driver.SETUP, 'VarSet(VAR_REPEL_STEP_COUNT, 60000);',
        'SetMoney(&gSaveBlock1Ptr->money, 500); gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;'
        + (' GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);' if args.ptbr else ''))
    battle = driver.replace_once(BATTLE, 'gPilotResult[11] == B_OUTCOME_CAUGHT',
                                 '!gPilotResult[17] && gPilotResult[11] == B_OUTCOME_CAUGHT')
    battle = driver.replace_once(battle, 'gPilotShot = 53;\n        gPilotStage = 3;',
                                 'gPilotShot = 53;\n        gPilotResult[17] = 1;\n        sCoastFrames = 0;')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = '#include "safari_zone.h"\n#include "money.h"\n' + driver.replace_once(driver.HOOK, anchor, battle + anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, ADMIT + anchor)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, route(), DESK)
    run_cases(build, out, 1)
    row = bytes.fromhex(re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    assert not row[7] and row[11] == 7 and 0 < row[12] < 30 and row[13] == 2, list(row[:19])
    assert row[9:11] == row[14:16] and any(row[9:11]), list(row[:19])
    assert row[16:19] == bytes([1, 1, 1]), list(row[:19])
    print('PASS Fuchsia payment, wild capture and retirement', list(row[:19]))


if __name__ == '__main__':
    main()
