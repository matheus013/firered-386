"""Verify Celio handoff states and Kanto regional advice on disposable mGBA builds."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

CELIO = ('MAP_ONE_ISLAND_POKEMON_CENTER_1F', 15, 7)
ROUTES = ('MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB', 3, 12)
SIGHTINGS = ('MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB', 11, 11)
CUBONE = ('MAP_LAVENDER_TOWN_POKEMON_CENTER_1F', 5, 7)
CASES = [CELIO]*4 + [ROUTES, ROUTES, SIGHTINGS, SIGHTINGS, CUBONE, CUBONE]

SETUP = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagClear(FLAG_HIDE_ONE_ISLAND_POKECENTER_CELIO);
    VarSet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, 4);
    VarSet(VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 9);
    if (gPilotCase <= 4) {
        FlagSet(FLAG_GOT_RUBY);
        AddBagItem(ITEM_TRI_PASS, 1);
        if (gPilotCase == 2 || gPilotCase == 3) FlagSet(FLAG_CELIO_RUBY_INSTALLED);
        else AddBagItem(ITEM_RUBY, 1);
    }
    if (gPilotCase == 6) {
        FlagSet(FLAG_WORLD_MAP_GOLDENROD_CITY);
        VarSet(VAR_JOHTO_STORY, 3);
        VarSet(VAR_0x40FC, 3);
    }
    if (gPilotCase == 8) FlagSet(FLAG_SYS_CAN_LINK_WITH_RS);
    if (gPilotCase == 10) FlagSet(FLAG_RESCUED_MR_FUJI);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""

INPUT = """
    if (sCoastIndex == sStops[gPilotCase] - 1) {
        if (sCoastFrames == 90) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 120) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200) {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames == 420) gPilotShot = 22;
        if (!field && sCoastFrames > 210 && sCoastFrames % 20 == 0)
            gPilotKeys = gPilotCase <= 2 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames < 450 || !field) return;
    }
"""
CHECK = """
            if (gPilotCase <= 4) {
                bool8 accepted = gPilotCase > 2;
                if (BagGetQuantityByItemId(ITEM_RUBY)
                    || BagGetQuantityByItemId(ITEM_TRI_PASS) != !accepted
                    || BagGetQuantityByItemId(ITEM_RAINBOW_PASS) != accepted
                    || FlagGet(FLAG_CELIO_RUBY_INSTALLED) != !accepted
                    || VarGet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F) != (accepted ? 5 : 4))
                    gPilotResult[7] = 9;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy')
    out = build/'handoff'
    out.mkdir(exist_ok=True)
    includes = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n'
    hook = includes + driver.HOOK
    for marker, text in [('    if (arrived && field && surf == step->surfing)', INPUT),
                         ('            gPilotResult[0] = sCoastIndex;', CHECK)]:
        hook = driver.replace_once(hook, marker, text + marker)
    setup = includes + '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + SETUP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    # The wandering Lass moves north twice during the approach.
    paths = [[p, ('UP', *p)] for p in CASES]
    for i in (8, 9):
        paths[i] = [CUBONE, ('UP', CUBONE[0], 5, 6), ('UP', CUBONE[0], 5, 5), ('UP', CUBONE[0], 5, 5)]
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup+'}\n'):
        run_paths(build, out, paths)
    assert (out/'sea-case9-step20.png').read_bytes() != (out/'sea-case10-step20.png').read_bytes()


if __name__ == '__main__':
    main()
