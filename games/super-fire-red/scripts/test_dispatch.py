"""Check the stone sequence, route notes and Goldenrod epilogue in isolated mGBA runs."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_hoenn_beacon import BOOT

INNER = 'MAP_HOENN_SEALED_CHAMBER_INNER_ROOM'
ROCK = (INNER, 14, 4)
ICE = (INNER, 6, 4)
STEEL = (INNER, 10, 4)
DESK = ('MAP_JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_6F', 10, 5)
COACH = ('MAP_HOENN_DEWFORD_TOWN_POKEMON_CENTER_2F', 12, 6)
GUIDE = ('MAP_HOENN_SEALED_CHAMBER_OUTER_ROOM', 7, 5)
CASES = [ROCK, ROCK, ICE, STEEL, ICE, STEEL] + [DESK]*9 + [COACH]*4 + [GUIDE]*4 + [
    ('MAP_JOHTO_MT_SILVER_SNOW', 3, 13), DESK,
    ('MAP_JOHTO_MT_SILVER_MOUNTAIN_SIDE', 17, 13),
    ('MAP_HOENN_UNDERWATER_ROUTE105', 24, 48),
    ('MAP_HOENN_UNDERWATER_ROUTE125', 70, 17),
    ('MAP_HOENN_UNDERWATER_ROUTE129', 40, 8),
    ('MAP_HOENN_UNDERWATER_ROUTE134', 62, 31),
    ('MAP_HOENN_UNDERWATER_SEALED_CHAMBER', 8, 9),
    ('MAP_JOHTO_SS_AQUA_EXTERIOR', 31, 9),
    ('MAP_JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY', 9, 7),
    STEEL, DESK,  # inventory at maximum capacity
]
# One approach per upstairs desk, including the League. Stage 0 to 19
# covers every hint boundary rather than sampling a single center.
CENTERS = [json.loads(path.read_bytes())['id']
           for path in sorted((driver.GAME/'data/maps').glob('Hoenn_*Pokemon*_2F/map.json'))]
assert len(CENTERS) == 16
CASES.extend((CENTERS[i % len(CENTERS)], 12, 6) for i in range(20))
CASES.extend([CASES[32]] * 10)
CASES.extend([('MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_2F', 8, 5)] * 2)
SETUP = """
    if (gPilotCase == 34) AddBagItem(ITEM_PP_MAX, 999);
    if (gPilotCase == 35) AddBagItem(ITEM_RARE_CANDY, 999);
    VarSet(VAR_0x40D3, gPilotCase == 25 ? 1 : gPilotCase == 26 ? 2 : 0);
    VarSet(VAR_0x40CD, gPilotCase != 1 && gPilotCase != 20 && gPilotCase != 27);
    VarSet(VAR_0x40CE, gPilotCase != 21 && gPilotCase != 28);
    VarSet(VAR_0x40D0, gPilotCase != 22 && gPilotCase != 29);
    VarSet(VAR_0x40D1, gPilotCase == 3 ? 1 : gPilotCase == 4 || gPilotCase == 5 || gPilotCase == 13 || gPilotCase == 34 ? 2 : gPilotCase < 6 ? 0 : 3);
    VarSet(VAR_0x40D2, 0);
    VarSet(VAR_JOHTO_STORY, gPilotCase == 7 ? 3 : 4);
    VarSet(VAR_HOENN_STORY, gPilotCase == 8 ? 18 : gPilotCase == 16 ? 0 : gPilotCase == 17 ? 10 : gPilotCase == 18 ? 18 : 19);
    VarSet(VAR_REGIONAL_REPORTS, gPilotCase == 9 ? 3 : 4);
    VarSet(VAR_0x40CB, gPilotCase == 10 ? 4 : 5);
    VarSet(VAR_0x40E3, gPilotCase == 11 ? 3 : 4);
    VarSet(VAR_0x40CC, gPilotCase == 12 ? 5 : 6);
    if (gPilotCase >= 36 && gPilotCase < 56)
        VarSet(VAR_HOENN_STORY, gPilotCase - 36);
    if (gPilotCase >= 56 && gPilotCase <= 65)
    {
        VarSet(VAR_JOHTO_STORY, gPilotCase == 56 ? 2 : gPilotCase == 60 ? 3 : 4);
        VarSet(VAR_0x402D, gPilotCase == 57 ? 0 : gPilotCase == 62 ? 1 : gPilotCase == 63 ? 2 : 3);
        VarSet(VAR_0x40F8, gPilotCase == 58 || gPilotCase == 64 ? 0 : 3);
        VarSet(VAR_0x40FD, gPilotCase == 59 ? 0 : 3);
        if (gPilotCase != 64) FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        else FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        if (gPilotCase < 64) FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
        else FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    }
    if (gPilotCase >= 66)
        VarSet(VAR_HOENN_STORY, gPilotCase == 66 ? 9 : 10);
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
"""
HOOK = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 600)
    {
        static u16 candy, pp;
        if (sCoastFrames == 1)
        {
            gPilotKeys = DPAD_UP;
            candy = BagGetQuantityByItemId(ITEM_RARE_CANDY);
            pp = BagGetQuantityByItemId(ITEM_PP_MAX);
        }
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 160)
        {
            if (field) gPilotResult[7] = 9;
            gPilotShot = 21;
        }
        if (sCoastFrames >= 180 && !field && sCoastFrames % 20 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 600)
        {
            static const u8 stones[] = {0,1,2,3,0,3};
            if (gPilotCase >= 24 && gPilotCase <= 26 && VarGet(VAR_0x40D3) != (gPilotCase == 24 ? 1 : 2)) gPilotResult[7] = 14;
            if (gPilotCase >= 27 && gPilotCase <= 29 &&
                !(VarGet(VAR_0x40CD) && VarGet(VAR_0x40CE) && VarGet(VAR_0x40D0))) gPilotResult[7] = 15;
            if (gPilotCase == 34 && (pp != 999 || VarGet(VAR_0x40D1) != 2)) gPilotResult[7] = 16;
            if (gPilotCase == 35 && candy != 999) gPilotResult[7] = 17;
            if (gPilotCase == 15 && candy != 3) gPilotResult[7] = 18;
            if (gPilotCase <= 6 && VarGet(VAR_0x40D1) != stones[gPilotCase-1]) gPilotResult[7] = 10;
            if (BagGetQuantityByItemId(ITEM_PP_MAX) != pp + (gPilotCase == 4)) gPilotResult[7] = 11;
            if (BagGetQuantityByItemId(ITEM_RARE_CANDY) != candy + (gPilotCase == 14 ? 3 : 0)) gPilotResult[7] = 12;
            if (VarGet(VAR_0x40D2) != (gPilotCase == 14 || gPilotCase == 15)) gPilotResult[7] = 13;
        }
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy')
    out = build / 'dispatch'
    out.mkdir(exist_ok=True)
    if args.before:
        run_paths(build, out, [[start] for start in CASES[:33]], baseline=True)
        return
    hook = '#include "save.h"\n#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, HOOK + anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);',
                               BOOT.replace('gPilotCase == 6', 'gPilotCase == 15'))
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, """
            if (gPilotCase == 14)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK) gPilotResult[7] = 19;
            }
""" + marker)
    setup = '#include "item.h"\n#include "constants/items.h"\n#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + SETUP + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[start, ('UP', *start)] for start in CASES])
    if len({(out/f'sea-case{i}-step20.png').read_bytes() for i in range(7, 14)}) != 7:
        raise RuntimeError('Expected seven distinct epilogue hints')
    for label, cases in [('Johto', range(56, 66)), ('Shipyard', (66, 67)), ('Hoenn', (36,40,42,46,47,51,53,54,55))]:
        if len({(out/f'sea-case{i}-step20.png').read_bytes() for i in cases}) != len(cases):
            raise RuntimeError(f'Repeated {label} hint at a story boundary')


if __name__ == '__main__':
    main()
