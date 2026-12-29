"""Lose to Falkner, verify the Violet respawn, then beat him in the same session."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists():
        parser.error('Use a disposable build')
    out = build / 'johto-retry'
    out.mkdir(exist_ok=True)
    setup = driver.SETUP.replace('HEAL_LOCATION_PALLET_TOWN', 'HEAL_LOCATION_VIOLET_CITY')
    setup = driver.replace_once(setup, '        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);', """
        {
            u16 weak = 1;
            u8 slot;
            VarSet(VAR_JOHTO_STORY, 3);
            for (slot = 0; slot < 2; slot++)
            {
                struct Pokemon *mon = &gPlayerParty[slot];
                move = slot ? MOVE_HEAT_WAVE : MOVE_ROCK_SLIDE;
                pp = 60;
                SetMonData(mon, MON_DATA_MOVE1, &move);
                SetMonData(mon, MON_DATA_PP1, &pp);
                SetMonData(mon, MON_DATA_HP, &weak);
                SetMonData(mon, MON_DATA_SPEED, &weak);
                SetMonData(mon, MON_DATA_ATK, &weak);
                SetMonData(mon, MON_DATA_SPATK, &weak);
            }
        }""")
    hook = """
#include "event_data.h"
#include "battle_setup.h"
#include "field_fadetransition.h"
""" + driver.HOOK
    hook = driver.replace_once(hook, '            gPilotResult[8]++;', """
            if (!(gBattleTypeFlags & BATTLE_TYPE_DOUBLE) || gTrainerBattleOpponent_A != 1016)
                gPilotResult[7] = 4;
            gPilotResult[8]++;""")
    hook = driver.replace_once(hook, '        if (gBattleOutcome != B_OUTCOME_WON)', """
        if (gPilotResult[8] == 1 && gBattleOutcome == B_OUTCOME_LOST)
        {
            gPilotResult[18] = 1;
            gPilotResult[20] = 0;
        }
        else if (gBattleOutcome != B_OUTCOME_WON)""")
    hook = driver.replace_once(hook, '        gPilotResult[9]++;', """
        if (gBattleOutcome == B_OUTCOME_WON) gPilotResult[9]++;""")
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, """
    if (step->keys && gPilotResult[8] < 2)
    {
        if (gPilotResult[8] == 1 && !gPilotResult[19])
        {
            if (field && group == MAP_GROUP(MAP_JOHTO_VIOLET_CITY_POKEMON_CENTER_1F)
                && map == MAP_NUM(MAP_JOHTO_VIOLET_CITY_POKEMON_CENTER_1F))
            {
                u16 power = 3000;
                u8 slot;
                if (FlagGet(GetTrainerFlagId(1016))) gPilotResult[7] = 5;
                for (slot = 0; slot < 2; slot++)
                {
                    struct Pokemon *mon = &gPlayerParty[slot];
                    if (GetMonData(mon, MON_DATA_HP) != GetMonData(mon, MON_DATA_MAX_HP))
                        gPilotResult[7] = 6;
                    SetMonData(mon, MON_DATA_ATK, &power);
                    SetMonData(mon, MON_DATA_SPATK, &power);
                    SetMonData(mon, MON_DATA_SPEED, &power);
                }
                gPilotResult[19] = 1;
                gPilotShot = 10;
                SetWarpDestination(step->group, step->map, -1, step->x, step->y);
                DoWarp();
                return;
            }
        }
        else if (arrived && field && !gPilotResult[20])
        {
            gPilotKeys = step->keys;
            gPilotResult[20] = 1;
            return;
        }
        if (sCoastFrames % 12 == 0) gPilotKeys = A_BUTTON;
        return;
    }
    if (step->keys && arrived && field && !FlagGet(GetTrainerFlagId(1016)))
        gPilotResult[7] = 7;
""" + anchor)
    origin = ('MAP_JOHTO_VIOLET_CITY_GYM', 9, 5)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup), patch.object(driver, 'ACTIVE', True):
        run_paths(build, out, [[origin, ('UP', *origin)]], timeout=180)
    row = bytes.fromhex(re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out / 'emulator.log').read_text())[1])
    if list(row[7:12]) != [0, 2, 1, 2, 0] or list(row[18:20]) != [1, 1]:
        raise RuntimeError(list(row[:21]))
    print('PASS Falkner loss, Violet Center healing, flag clear, rematch won and flag set')


if __name__ == '__main__':
    main()
