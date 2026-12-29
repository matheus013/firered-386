"""Probe the regional story choices in a disposable mGBA build."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_hoenn_beacon import BOOT

VIOLET = ('MAP_JOHTO_VIOLET_CITY', 27, 25)
MUSEUM = ('MAP_HOENN_SLATEPORT_CITY_OCEANIC_MUSEUM_1F', 2, 8)

LAKE = ('MAP_JOHTO_LAKE_OF_RAGE', 32, 36)
YARD = ('MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_1F', 10, 8)

TOWER = ('MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_2F', 10, 7)
SPACE = ('MAP_HOENN_MOSSDEEP_CITY_SPACE_CENTER_1F', 6, 5)

BEACH = ('MAP_HOENN_SLATEPORT_CITY', 5, 44)

DESK = ('MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_1F', 3, 8)
CHART = ('MAP_HOENN_SLATEPORT_CITY', 20, 38)

LIGHTHOUSE = ('MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE_2F', 10, 7)
CHIMNEY = ('MAP_HOENN_MT_CHIMNEY', 13, 7)

FIRST_BOAT = ('MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE_1F', 3, 8)
TIDES = ('MAP_HOENN_LILYCOVE_CITY', 35, 38)

INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 1050)
    {
        bool8 violet = gPilotCase <= 3;
        bool8 accept = gPilotCase == 2 || gPilotCase == 5 || (gPilotCase >= 10 && !(gPilotCase & 1));
        bool8 replay = gPilotCase == 3 || gPilotCase == 6;
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 155)
        {
            if (field) gPilotResult[7] = 7;
            gPilotShot = 23;
        }
        if (sCoastFrames == 170 || (!violet && gPilotCase <= 6 && sCoastFrames == 320)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 465) gPilotShot = 21;
        if (!replay && sCoastFrames == 490) gPilotKeys = accept ? A_BUTTON : B_BUTTON;
        if (sCoastFrames == 620) gPilotShot = 22;
        if (gPilotCase >= 23 && sCoastFrames == 655) gPilotKeys = A_BUTTON;
        if (gPilotCase >= 23 && sCoastFrames == 810) gPilotShot = 24;
        // The blue valve instruction wraps to a third line in Portuguese.
        if (gPilotCase == 36 && sCoastFrames > 825 && sCoastFrames <= 910)
        {
            if (sCoastFrames == 910) gPilotShot = 25;
            return;
        }
        if (!field && sCoastFrames >= (gPilotCase >= 23 ? 825 : 640) && sCoastFrames % 15 == 0)
            gPilotKeys = B_BUTTON;
        if (sCoastFrames == 1050)
        {
            if (gPilotCase >= 39)
            {
                if (!field || VarGet(VAR_0x40F8) != 3
                    || VarGet(VAR_SLATEPORT_BULLETIN) != 0
                    || VarGet(VAR_HOENN_STORY) != (gPilotCase >= 43 ? 13 : 12))
                    gPilotResult[7] = 13;
            }
            else if (gPilotCase >= 31)
            {
                if (!field || VarGet(VAR_0x40F8) != (gPilotCase >= 33 ? 2 : 1)
                    || VarGet(VAR_OLIVINE_BULLETIN) != 0
                    || VarGet(VAR_HOENN_STORY) != (gPilotCase >= 37 ? 11 : 10))
                    gPilotResult[7] = 12;
            }
            else if (gPilotCase >= 23)
            {
                if (!field || !FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN))
                    || VarGet(VAR_0x402E) != (gPilotCase >= 25)
                    || VarGet(VAR_HOENN_STORY) != (gPilotCase >= 29 ? 10 : 9)
                    || VarGet(VAR_0x402D) != 3)
                    gPilotResult[7] = 11;
            }
            else if (gPilotCase >= 15)
            {
                if (!field || FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN))
                    || FlagGet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT)) != (gPilotCase == 17 || gPilotCase == 18)
                    || VarGet(VAR_HOENN_STORY) != (gPilotCase >= 21 ? 8 : 7)
                    || VarGet(VAR_0x402D) != 3)
                    gPilotResult[7] = 10;
            }
            else if (gPilotCase >= 11)
            {
                if (!field || FlagGet(FLAG_UNUSED_0x4AF) != (gPilotCase <= 12)
                    || FlagGet(FLAG_0x145) || VarGet(VAR_HOENN_STORY) != 16
                    || CheckBagHasItem(ITEM_AURORA_TICKET, 1))
                    gPilotResult[7] = 9;
            }
            else if (gPilotCase >= 7)
            {
                if (!field || FlagGet(FLAG_UNUSED_0x4AF) != (gPilotCase == 8)
                    || FlagGet(FLAG_0x145) != (gPilotCase >= 9)
                    || VarGet(VAR_HOENN_STORY) != 17 || VarGet(VAR_0x402E) != 1)
                    gPilotResult[7] = 8;
            }
            else if (!field || FlagGet(violet ? FLAG_UNUSED_0x4AF : FLAG_0x145) != (accept || replay))
                gPilotResult[7] = 5;
            if (BagGetQuantityByItemId(ITEM_DIVE_BALL) != (violet && (accept || replay) ? 3 : 0))
                gPilotResult[7] = 6;
        }
        return;
    }
"""

CONFIG = """
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    VarSet(VAR_JOHTO_STORY, 3);
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x402E, 1);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    VarSet(VAR_HOENN_STORY, gPilotCase >= 11 ? 16 : 17);
    if (gPilotCase >= 39)
    {
        VarSet(VAR_SLATEPORT_BULLETIN, 0);
        VarSet(VAR_0x40F8, 3);
        VarSet(VAR_HOENN_STORY, gPilotCase >= 43 ? 13 : 12);
    }
    else if (gPilotCase >= 31)
    {
        VarSet(VAR_OLIVINE_BULLETIN, 0);
        VarSet(VAR_0x40F8, gPilotCase >= 33 ? 2 : 1);
        VarSet(VAR_HOENN_STORY, gPilotCase >= 37 ? 11 : 10);
    }
    else if (gPilotCase >= 23)
    {
        FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        VarSet(VAR_0x402E, gPilotCase >= 25);
        VarSet(VAR_HOENN_STORY, gPilotCase >= 29 ? 10 : 9);
    }
    else if (gPilotCase >= 15)
    {
        FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
        if (gPilotCase == 17 || gPilotCase == 18)
            FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        else
            FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        VarSet(VAR_0x402E, 0);
        VarSet(VAR_HOENN_STORY, gPilotCase >= 21 ? 8 : 7);
    }
    if (gPilotCase == 8 || gPilotCase == 11 || gPilotCase == 12) FlagSet(FLAG_UNUSED_0x4AF);
    if (gPilotCase >= 9 && gPilotCase <= 10) FlagSet(FLAG_0x145);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled build')
    (build/'memories-pt').mkdir(exist_ok=True)
    starts = [VIOLET]*3 + [MUSEUM]*3 + [LAKE]*2 + [YARD]*2 + [TOWER]*2 + [SPACE]*2
    starts += [TOWER]*4 + [BEACH]*4 + [DESK]*4 + [CHART]*4
    starts += [LIGHTHOUSE]*4 + [CHIMNEY]*4 + [FIRST_BOAT]*2 + [TIDES]*4
    paths = [[start, ('RIGHT' if start == VIOLET else 'UP', *start)] for start in starts]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "battle_setup.h"\n#include "item.h"\n#include "event_data.h"\n#include "constants/items.h"\n' + driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    # Reset the emulated machine and load the flash save instead of granting
    # the "already collected" flag in the setup for cases 3 and 6.
    boot = BOOT.replace("gPilotCase == 6", "gPilotCase == 3 || gPilotCase == 6")
    hook = '#include "save.h"\n' + driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', boot)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, """
            if (gPilotCase == 2 || gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 14;
            }
""" + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = setup.rstrip().removesuffix('}') + CONFIG + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, build/'memories-pt', paths)
    pairs = [(7, 8, 22)] + [(i, i+1, 21) for i in range(9, len(starts), 2)]
    # Listening and identification must also change after the first battle.
    for a, b, shot in pairs + [(16, 18, 21), (20, 22, 21), (24, 26, 21), (28, 30, 21), (32, 34, 21), (36, 38, 21), (42, 44, 21)]:
        frames = [(build/'memories-pt'/f'sea-case{i}-step{shot}.png').read_bytes() for i in (a, b)]
        if frames[0] == frames[1]:
            raise RuntimeError(f'No visible dialogue change between cases {a} and {b}')


if __name__ == '__main__':
    main()
