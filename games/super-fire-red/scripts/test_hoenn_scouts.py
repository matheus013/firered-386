"""Talk to the shipyard scouts in order, fight doubles, then try both again."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases
from region_battle_save import add_save_check, verify_save

ROOM = 'MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_2F'
# Start with the hiker, who must refuse battle until the sailor is beaten.
PATH = [('UP', 6), ('LEFT', 5), ('LEFT', 4), ('UP', 4), ('RIGHT', 5), ('RIGHT', 6),
        ('UP', 6), ('UP', 6), ('LEFT', 5), ('LEFT', 4), ('UP', 4)]

INTERACT = """
    if (step->keys == DPAD_UP && sCoastFrames <= 380)
    {
        if (sCoastFrames < 9) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 24) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 147)
        {
            if (field) gPilotResult[7] = 5;
            gPilotShot = 21 + sCoastIndex;
        }
        if (sCoastFrames >= 170 && sCoastFrames % 12 == 0)
            gPilotKeys = B_BUTTON;
        return;
    }
"""

BOOST = """
        {
            u16 power = 3500;
            u8 i;
            move = MOVE_SWIFT;
            for (i = 0; i < 2; i++)
            {
                struct Pokemon *mon = &gPlayerParty[i];
                SetMonData(mon, MON_DATA_MOVE1, &move);
                SetMonData(mon, MON_DATA_PP1, &pp);
                SetMonData(mon, MON_DATA_ATK, &power);
                SetMonData(mon, MON_DATA_SPATK, &power);
                SetMonData(mon, MON_DATA_SPEED, &power);
            }
        }
"""

CHECK = """
            if (gPilotResult[8] >= 2 || !(gBattleTypeFlags & BATTLE_TYPE_DOUBLE))
            {
                gPilotResult[7] = 4;
                gPilotStage = 3;
                return;
            }
            gPilotResult[20 + gPilotResult[8]] = sCoastIndex;
            gPilotResult[22 + gPilotResult[8]] = gTrainerBattleOpponent_A;
            gPilotResult[24 + gPilotResult[8]] = gTrainerBattleOpponent_A >> 8;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists():
        parser.error('Use a disposable compiled copy')
    out = build/('scouts-pre' if args.baseline else 'scouts-pt' if args.ptbr else 'scouts')
    out.mkdir(exist_ok=True)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    config = '\n    VarSet(VAR_HOENN_STORY, 7);\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();'+config)
    setup = driver.replace_once(setup, '        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);', BOOST)
    hook = '#include "event_data.h"\n' + driver.HOOK
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, INTERACT + anchor)
    anchor = '            gPilotResult[8]++;'
    hook = driver.replace_once(hook, anchor, CHECK + anchor)
    anchor = '        gPilotResult[16] = species;'
    hook = driver.replace_once(hook, anchor, """
        if (sCoastFrames < 1800 && sCoastFrames % 90 == 0)
            gPilotShot = 41 + (gPilotResult[8] - 1) * 20 + sCoastFrames / 90;
""" + anchor)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, anchor, '            gPilotResult[26] = VarGet(VAR_HOENN_STORY);\n'+anchor)
    steps = [(key, 'POS', ROOM, x, 4, 0) for key,x in PATH]
    if args.baseline:
        steps = [('LEFT','POS',ROOM,5,4,0)]
    if not args.baseline:
        hook = add_save_check(hook, 'VAR_HOENN_STORY', 9,
                              ('TRAINER_HOENN_AQUA_SCOUT', 'TRAINER_HOENN_MAGMA_SCOUT'))
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup), patch.object(driver,'ACTIVE',True):
        driver.instrument(build, steps, (ROOM,6,4))
    if args.baseline:
        run_cases(build, out, 1)
    else:
        verify_save(build, out)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = list(bytes.fromhex(match[1])[:27])
    assert row[0] == len(steps)+1, row
    if args.baseline:
        assert not row[8] and row[26] == 7, row
    else:
        assert row[7:12] == [0,2,2,2,0], row
        assert row[20:] == [4,7,242,243,3,3,9], row
    print('PASS', row)


if __name__ == '__main__':
    main()
