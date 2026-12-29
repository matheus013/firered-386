"""Check the League register, live championship broadcast and save persistence."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_relay import HOST
from test_hoenn_beacon import BOOT
from test_hoenn_league import CITY
from test_victory_road import run_paths

HALL = (CITY + '_HALL_OF_FAME', 7, 5)
SCENES = (HALL, HOST, HALL, HALL, HOST, HOST, HALL, HOST, HOST, HALL, HALL, HOST)
SCENES += (HALL,) * 8 + (HOST,) * 8
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 1100)
    {
        if (sCoastFrames == 50)
            gPilotKeys = map == MAP_NUM(MAP_HOENN_EVER_GRANDE_CITY_HALL_OF_FAME) && group == MAP_GROUP(MAP_HOENN_EVER_GRANDE_CITY_HALL_OF_FAME) ? DPAD_UP : DPAD_RIGHT;
        if (sCoastFrames == 75) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 225) gPilotShot = 20;
        if (sCoastFrames == 240 && gPilotCase != 4 && gPilotCase != 8) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 490) gPilotShot = 21;
        if (!field && sCoastFrames >= 520 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
LEADERS = """
        static const u16 leaders[] = {
            TRAINER_LEADER_ROXANNE,
            TRAINER_LEADER_BRAWLY,
            TRAINER_LEADER_WATTSON,
            TRAINER_LEADER_FLANNERY,
            TRAINER_LEADER_NORMAN,
            TRAINER_LEADER_WINONA,
            TRAINER_LEADER_TATE_LIZA,
            TRAINER_LEADER_JUAN,
            TRAINER_JOHTO_FALKNER,
            TRAINER_JOHTO_BUGSY,
            TRAINER_JOHTO_WHITNEY,
            TRAINER_JOHTO_MORTY,
            TRAINER_JOHTO_CHUCK,
            TRAINER_JOHTO_JASMINE,
            TRAINER_JOHTO_PRYCE,
            TRAINER_JOHTO_CLAIR,
        };
"""
PREP = """
    {
""" + LEADERS + """
        u8 i;
        static const u8 initial[] = {17,18,16,17,18,19,17,18,18,18,19,17};
        VarSet(VAR_0x402D, 3);
        VarSet(VAR_0x402F, 3);
        VarSet(VAR_0x40FC, 4);
        VarSet(VAR_0x40FD, gPilotCase == 2 ? 0 : gPilotCase == 9 ? 2 : 3);
        VarSet(VAR_HOENN_STORY, gPilotCase <= 12 ? initial[gPilotCase-1] : (gPilotCase <= 20 ? 17 : 18));
        for (i = 0; i < ARRAY_COUNT(leaders); i++)
        {
            if (gPilotCase == i + 13)
                FlagClear(GetTrainerFlagId(leaders[i]));
            else
                FlagSet(GetTrainerFlagId(leaders[i]));
        }
        FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
        FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_SIDNEY));
        FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_PHOEBE));
        FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_GLACIA));
        FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_DRAKE));
        FlagSet(GetTrainerFlagId(TRAINER_LEADER_WALLACE));
        if (gPilotCase == 7) FlagClear(GetTrainerFlagId(TRAINER_ELITE_FOUR_GLACIA));
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""
CHECK = """
            static const u8 states[] = {18,18,16,17,19,19,17,18,18,18,19,17};
            if (VarGet(VAR_HOENN_STORY) != (gPilotCase <= 12 ? states[gPilotCase-1] : (gPilotCase <= 20 ? 17 : 18)))
                gPilotResult[7] = 15;
            if (gPilotCase == 6)
            {
""" + LEADERS + """
                unsigned i;
                for (i = 0; i < ARRAY_COUNT(leaders); i++)
                    if (!FlagGet(GetTrainerFlagId(leaders[i])))
                        gPilotResult[7] = 17;
            }
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 10;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / ('finale75pre' if args.before else 'finale75pt' if args.ptbr else 'finale75en')
    out.mkdir(exist_ok=True)
    hook = '#include "battle_setup.h"\n#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    if not args.before:
        hook = driver.replace_once(hook, marker, CHECK + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, TALK + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[start] for start in (SCENES[:2] if args.before else SCENES)])


    if not args.before:
        for first in (13, 21):
            hints = {(out / f'sea-case{i}-step19.png').read_bytes() for i in range(first, first + 8)}
            if len(hints) != 8:
                raise RuntimeError(f'Missing badge messages not distinct for group {first}')


if __name__ == '__main__':
    main()
