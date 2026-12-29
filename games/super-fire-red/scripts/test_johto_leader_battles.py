"""Exercise eight real Johto gym double battles in a disposable build with boosted player stats."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--routes", action="store_true", help="Walk all eight puzzles and return to the street")
    group.add_argument("--before", action="store_true", help="Capture the old maps with original map.json files")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists():
        parser.error("Use a disposable build")
    out = build / ("johto-before" if args.before else "johto-battles")
    out.mkdir(exist_ok=True)
    leaders = [
        ('VIOLET_CITY', 9, 5, 'UP'), ('AZALEA_TOWN', 11, 7, 'UP'),
        ('GOLDENROD_CITY', 15, 9, 'UP'), ('ECRUTEAK_CITY', 4, 4, 'RIGHT'),
        ('CIANWOOD_CITY', 10, 2, 'RIGHT'), ('OLIVINE_CITY', 8, 5, 'UP'),
        ('MAHOGANY_TOWN', 12, 5, 'UP'), ('BLACKTHORN_CITY', 20, 7, 'UP'),
    ]
    paths = []
    for city, x, y, direction in leaders:
        start = ('MAP_JOHTO_' + city + '_GYM', x, y)
        paths.append([start, (direction, *start)])
    if args.routes:
        import test_ecruteak_ridge as ridge
        import test_goldenrod_gym as gates
        import test_johto_gyms as gyms
        import test_johto_platforms as lifts
        import test_johto_switches as switches
        import test_mahogany_ice as ice
        routes = [switches.paths()[0], lifts.paths()[0], gates.cases(False)[0], ridge.cases(False)[1],
                  switches.paths()[1], gyms.paths(False)[4], ice.path(False), lifts.paths()[1]]
        for path, route in zip(paths, routes):
            assert path[0] in [step[1:4] for step in route[1:]], path[0]
        out = build / "gym-leaders-doors"
        out.mkdir(exist_ok=True)
        run_paths(build, out, routes, checkpoints=True)
        return
    if args.before:
        run_paths(build, out, [path[:1] for path in paths])
        return
    setup = driver.replace_once(driver.SETUP, "        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);", """
        {
            u16 power = 3000;
            u8 slot;
            VarSet(VAR_JOHTO_STORY, 3);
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
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "event_data.h"\n#include "battle_setup.h"\n' + driver.replace_once(driver.HOOK, anchor, """
    if (step->keys)
    {
        if (!gPilotResult[8])
        {
            if (sCoastFrames == 1) gPilotKeys = step->keys;
            if (sCoastFrames >= 20 && sCoastFrames % 12 == 0) gPilotKeys = A_BUTTON;
            return;
        }
        if (field && !FlagGet(GetTrainerFlagId(1015 + gPilotCase)))
            gPilotResult[7] = 5;
    }
""" + anchor)
    hook = driver.replace_once(hook, "            gPilotResult[8]++;", """
            if (!(gBattleTypeFlags & BATTLE_TYPE_DOUBLE))
                gPilotResult[7] = 4;
            gPilotResult[8]++;""")
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup), patch.object(driver, "ACTIVE", True):
        run_paths(build, out, paths, timeout=300)
    rows = re.findall(r"case=(\d+) stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    for case, data in rows:
        row = bytes.fromhex(data)
        if list(row[7:12]) != [0, 1, 1, 1, 0] or int.from_bytes(row[14:16], "little") != 1015 + int(case):
            raise RuntimeError((case, list(row[:18])))
    print("PASS eight Johto double battles and trainer flags")


if __name__ == "__main__":
    main()
