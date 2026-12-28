"""Exercise two Radio Tower doubles in a disposable build with boosted player stats."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_rocket_radio import ROUTES, plan
from region_battle_save import add_save_check, verify_save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists():
        parser.error("Use a disposable build")
    out = build / ("invasion-pt" if args.ptbr else "invasion")
    out.mkdir(exist_ok=True)
    start, legs = ROUTES['radio_east']
    steps = plan(start, legs)
    setup = driver.replace_once(driver.SETUP, "        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);", """
        {
            u16 power = 3000;
            u8 slot;
            for (slot = 0; slot < 2; slot++)
            {
                struct Pokemon *mon = &gPlayerParty[slot];
                move = slot ? MOVE_HEAT_WAVE : MOVE_ROCK_SLIDE;
                pp = 60;
                SetMonData(mon, MON_DATA_MOVE1, &move);
                SetMonData(mon, MON_DATA_PP1, &pp);
                SetMonData(mon, MON_DATA_ATK, &power);
                SetMonData(mon, MON_DATA_SPATK, &power);
                SetMonData(mon, MON_DATA_SPEED, &power);
            }
        }""")
    setup = '#include "game_settings.h"\n' + driver.replace_once(setup, '    WarpIntoMap();',
        '    WarpIntoMap();\n    VarSet(VAR_0x402D, 3);\n    GameSettings_SetLanguage(' +
        ('GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN') + ');')
    hook = driver.replace_once(driver.HOOK, "            gPilotResult[8]++;", """
            if (gPilotResult[8] >= 2 || !(gBattleTypeFlags & BATTLE_TYPE_DOUBLE))
            {
                gPilotResult[7] = 4;
                gPilotStage = 3;
                return;
            }
            gPilotResult[20 + gPilotResult[8] * 2] = gTrainerBattleOpponent_A;
            gPilotResult[21 + gPilotResult[8] * 2] = gTrainerBattleOpponent_A >> 8;
            gPilotResult[8]++;
            gPilotResult[30] = gPilotResult[31] = 0;""")
    hook = driver.replace_once(hook, "        gPilotResult[16] = species;", """
        if (gPilotResult[30] < 12 && ++gPilotResult[31] == 90)
        {
            gPilotResult[31] = 0;
            gPilotShot = 41 + (gPilotResult[8]-1)*12 + gPilotResult[30]++;
        }
        gPilotResult[16] = species;""")
    hook = '#include "battle_setup.h"\n#include "event_data.h"\n#include "constants/opponents.h"\n' + hook
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, """
    if (arrived && map == MAP_NUM(MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_5F)
        && group == MAP_GROUP(MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_5F)
        && ((x == 26 && y == 5 && !gPilotResult[8])
            || (x == 28 && y == 9 && gPilotResult[8] == 1)))
    {
        if (sCoastFrames > 50)
            gPilotKeys = sCoastFrames % 16 < 3 ? A_BUTTON : (x == 26 ? DPAD_DOWN : DPAD_RIGHT);
        if (sCoastFrames == 160) gPilotShot = 71 + gPilotResult[8];
        return;
    }
""" + marker)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, """
            if (!FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT))
                || !FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN)))
                gPilotResult[7] = 6;
""" + marker)
    hook = add_save_check(hook, 'VAR_0x402D', 3,
                          ('TRAINER_JOHTO_ROCKET_SCOUT', 'TRAINER_JOHTO_ROCKET_ADMIN'))
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup), patch.object(driver, "ACTIVE", True):
        driver.instrument(build, steps, start)
    verify_save(build, out)
    match = re.search(r"case=1 stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    if not match:
        raise RuntimeError("No final emulator record")
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], "little")
    if done != len(steps)+1 or list(row[7:12]) != [0,2,2,2,0] or list(row[20:24]) != [240,3,241,3]:
        raise RuntimeError((done, list(row[:25]), steps[done-1] if 0 < done <= len(steps) else None))
    print("PASS both Rocket doubles and return to Goldenrod")


if __name__ == "__main__":
    main()
