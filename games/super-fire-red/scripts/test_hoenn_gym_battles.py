"""Probe all eight Hoenn leaders with a boosted pair in isolated mGBA cases."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

GYMS = [
    ('MAP_HOENN_RUSTBORO_CITY_GYM', 5, 3, 27),
    ('MAP_HOENN_DEWFORD_TOWN_GYM', 4, 4, 28),
    ('MAP_HOENN_MAUVILLE_CITY_GYM', 4, 3, 82),
    ('MAP_HOENN_LAVARIDGE_TOWN_GYM_1F', 13, 10, 83),
    ('MAP_HOENN_PETALBURG_CITY_GYM', 4, 3, 84),
    ('MAP_HOENN_FORTREE_CITY_GYM', 15, 3, 85),
    ('MAP_HOENN_MOSSDEEP_CITY_GYM', 6, 4, 29),
    ('MAP_HOENN_SOOTOPOLIS_CITY_GYM_1F', 8, 3, 38),
]

BOOST = """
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
        }
"""

CHALLENGE = """
    if (sCoastIndex == sStops[gPilotCase-1] + 1)
    {
        if (!gPilotResult[9])
        {
            if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
            if (sCoastFrames > 24 && sCoastFrames % 12 == 0) gPilotKeys = A_BUTTON;
            return;
        }
        if (!field)
        {
            if (sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
            return;
        }
        if (!FlagGet(GetTrainerFlagId(gPilotResult[14]))) gPilotResult[7] = 5;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists():
        parser.error("Use a disposable compiled build")
    out = build / "hoenn-gym-battles"
    out.mkdir(exist_ok=True)
    paths = [[(name, x, y), ('UP', name, x, y)] for name, x, y, _ in GYMS]
    setup = driver.replace_once(driver.SETUP, "        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);", BOOST)
    hook = driver.replace_once(driver.HOOK, "            gPilotResult[8]++;", """
            if (!(gBattleTypeFlags & BATTLE_TYPE_DOUBLE)) gPilotResult[7] = 4;
            gPilotResult[8]++;""")
    hook = driver.replace_once(hook, "        gPilotResult[16] = species;", """
        if (sCoastFrames == 220) gPilotShot = 41;
        gPilotResult[16] = species;""")
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "event_data.h"\n#include "battle_setup.h"\n' + driver.replace_once(hook, anchor, CHALLENGE + anchor)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup), patch.object(driver, 'ACTIVE', True):
        run_paths(build, out, paths, timeout=480)
    rows = re.findall(r"case=(\d+) stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    if len(rows) != len(GYMS):
        raise RuntimeError(rows)
    for (case, data), (name, _, _, trainer) in zip(rows, GYMS):
        row = bytes.fromhex(data)
        if list(row[7:12]) != [0, 1, 1, 1, 0] or int.from_bytes(row[14:16], 'little') != trainer:
            raise RuntimeError((name, case, list(row[:17])))
    print("PASS 8 leader battles, doubles and victory flags")


if __name__ == '__main__':
    main()
