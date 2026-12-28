"""Climb Trainer Hill with boosted stats, claim the prize and walk back."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_sea_routes import run_cases


GATE = 'MAP_JOHTO_GATE_ROUTE40_TRAINER_HILL_COURTYARD'
BASE = 'MAP_JOHTO_TRAINER_HILL_'
LOBBY = BASE + 'ENTRANCE'
ROOF = BASE + 'ROOF'


def route():
    start = (GATE, 7, 2)
    steps = []

    def move(key, room, x, y):
        steps.append((key, 'MAP' if room != (steps[-1][2] if steps else GATE) else 'POS', room, x, y, 0))

    for y in range(16, 1, -1):
        move('UP', LOBBY, 9, y)
    for floor in range(1, 5):
        room = BASE + str(floor) + 'F'
        move('UP', room, 2, 1)
        for y in range(2, 7):
            move('DOWN', room, 2, y)
        for x in range(3, 13):
            move('RIGHT', room, x, 6)
        for y in range(5, 1, -1):
            move('UP', room, 12, y)
    move('UP', ROOF, 9, 5)
    for y in range(6, 9):
        move('DOWN', ROOF, 9, y)
    for x in range(10, 13):
        move('RIGHT', ROOF, x, 8)
    for x in range(11, 8, -1):
        move('LEFT', ROOF, x, 8)
    for y in (7, 6):
        move('UP', ROOF, 9, y)
    for floor in range(4, 0, -1):
        room = BASE + str(floor) + 'F'
        move('UP', room, 12, 1)
        for y in range(2, 7):
            move('DOWN', room, 12, y)
        for x in range(11, 1, -1):
            move('LEFT', room, x, 6)
        for y in range(5, 1, -1):
            move('UP', room, 2, y)
    move('UP', LOBBY, 9, 1)
    for y in range(2, 17):
        move('DOWN', LOBBY, 9, y)
    move('DOWN', GATE, 7, 2)
    return start, steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists():
        parser.error("Use a disposable build")
    out = build / ("hill-pt" if args.ptbr else "hill")
    out.mkdir(exist_ok=True)
    start, steps = route()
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
            if (gPilotResult[8] >= 4 || !(gBattleTypeFlags & BATTLE_TYPE_DOUBLE))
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
    hook = '#include "item.h"\n#include "constants/items.h"\n#include "battle_setup.h"\n#include "event_data.h"\n#include "constants/opponents.h"\n' + hook
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, """
    if (arrived && x == 12 && y == 3 && group == MAP_GROUP(MAP_JOHTO_TRAINER_HILL_1F)
        && map == MAP_NUM(MAP_JOHTO_TRAINER_HILL_1F) + gPilotResult[8] && gPilotResult[8] < 4)
    {
        if (sCoastFrames > 50) gPilotKeys = sCoastFrames % 16 < 3 ? A_BUTTON : DPAD_UP;
        if (sCoastFrames == 160) gPilotShot = 91 + gPilotResult[8];
        return;
    }
    if (arrived && x == 12 && y == 8 && map == MAP_NUM(MAP_JOHTO_TRAINER_HILL_ROOF)
        && !FlagGet(FLAG_0x8EF))
    {
        if (sCoastFrames >= 40 && sCoastFrames < 46) gPilotKeys = DPAD_UP;
        if (sCoastFrames > 65 && sCoastFrames % 16 < 3) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 145) gPilotShot = 95;
        return;
    }
""" + marker)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, """
            if (!FlagGet(FLAG_0x8EF) || BagGetQuantityByItemId(ITEM_LEFTOVERS) != 1) gPilotResult[7] = 6;
""" + marker)
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup), patch.object(driver, "ACTIVE", True):
        driver.instrument(build, steps, start)
    run_cases(build, out, 1)
    match = re.search(r"case=1 stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    if not match:
        raise RuntimeError("No final emulator record")
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], "little")
    if done != len(steps)+1 or list(row[7:12]) != [0,4,4,4,0] or list(row[20:28]) != [244,3,245,3,246,3,247,3]:
        raise RuntimeError((done, list(row[:25]), steps[done-1] if 0 < done <= len(steps) else None))
    print("PASS four doubles and return to Route 40")


if __name__ == "__main__":
    main()
