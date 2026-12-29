"""Exercise five real double battles in a disposable build with boosted player stats."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_league import CITY, plan
from test_hoenn_gym_battles import GYMS
from test_sea_routes import run_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists():
        parser.error("Use a disposable build")
    out = build / "league-battles"
    out.mkdir(exist_ok=True)
    steps = plan()
    setup = driver.replace_once(driver.SETUP, "        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);", """
        {
            u16 power = 3000;
            u8 slot;
            VarSet(VAR_HOENN_STORY, 17);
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
    # The register now checks eight gym victories as well as the five battles below.
    flags = "\n".join(f"        FlagSet(GetTrainerFlagId({gym[3]}));" for gym in GYMS)
    setup = driver.replace_once(setup, "            VarSet(VAR_HOENN_STORY, 17);", flags + "\n            VarSet(VAR_HOENN_STORY, 17);")
    hook = driver.replace_once(driver.HOOK, "            gPilotResult[8]++;", """
            if (gPilotResult[8] >= 5 || !(gBattleTypeFlags & BATTLE_TYPE_DOUBLE))
            {
                gPilotResult[7] = 4;
                gPilotStage = 3;
                return;
            }
            gPilotResult[20 + gPilotResult[8]] = gTrainerBattleOpponent_A;
            gPilotResult[8]++;
            gPilotResult[30] = gPilotResult[31] = 0;""")
    hook = driver.replace_once(hook, "        gPilotResult[16] = species;", """
        if (gPilotResult[30] < 12 && ++gPilotResult[31] == 90)
        {
            gPilotResult[31] = 0;
            gPilotShot = 41 + (gPilotResult[8]-1)*12 + gPilotResult[30]++;
        }
        gPilotResult[16] = species;""")
    hook = driver.replace_once(hook, "        gPilotKeys = step->keys;", """
        gPilotKeys = step->y == 3 && step->x == 6 && step->keys == DPAD_UP
            && sCoastFrames % 16 == 1 ? A_BUTTON : step->keys;""")
    # After the fifth real battle, use the register before walking back.
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "event_data.h"\n' + driver.replace_once(hook, anchor, """
    if (step->group == MAP_GROUP(MAP_HOENN_EVER_GRANDE_CITY_HALL_OF_FAME)
        && step->map == MAP_NUM(MAP_HOENN_EVER_GRANDE_CITY_HALL_OF_FAME)
        && step->x == 7 && step->y == 6 && step->keys == DPAD_DOWN)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 50 || sCoastFrames == 240) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 220) gPilotShot = 110;
        if (sCoastFrames == 490) gPilotShot = 111;
        if (!field && sCoastFrames > 500 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames < 940) return;
        if (VarGet(VAR_HOENN_STORY) != 18) gPilotResult[7] = 15;
    }
""" + anchor)
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup), patch.object(driver, "ACTIVE", True):
        driver.instrument(build, steps, (CITY, 18, 6))
    run_cases(build, out, 1)
    match = re.search(r"case=1 stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    if not match:
        raise RuntimeError("No final emulator record")
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], "little")
    if done != len(steps)+1 or list(row[7:12]) != [0,5,5,5,0] or list(row[20:25]) != [25,26,87,88,86]:
        raise RuntimeError((done, list(row[:25]), steps[done-1] if 0 < done <= len(steps) else None))
    print("PASS five double battles, Hall of Fame registration and return")


if __name__ == "__main__":
    main()
