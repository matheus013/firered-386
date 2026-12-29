"""Exercise contest and shared Mossdeep quotas, with prepared encounters in mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_national_park import PARK
from test_victory_road import run_paths

BUTTERFREE = (PARK, 6, 9)
PINSIR = (PARK, 15, 6)
SCYTHER = (PARK, 24, 9)
LATIOS = ('MAP_HOENN_MOSSDEEP_CITY', 67, 17)
JIRACHI = ('MAP_HOENN_MOSSDEEP_CITY_SPACE_CENTER_2F', 6, 3)
# Normal, available, duplicate, and already spent at each of the three main prompts.
# Cases 5-6 save/reload Pinsir after a prepared Butterfree battle start.
CASES = [BUTTERFREE]*4 + [PINSIR]*2 + [LATIOS]*4 + [JIRACHI]*4 + [SCYTHER]

INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 570)
    {
        if (sCoastFrames == 1)
        {
            // Call the same battle-start hook as a first encounter that ended
            // without capture. No battle outcome restores the opportunity.
            if (gPilotCase == 4 || gPilotCase == 5 || gPilotCase == 10
                || gPilotCase == 14 || gPilotCase == 15)
            {
                u16 first = gPilotCase == 10 ? SPECIES_JIRACHI :
                    gPilotCase == 14 ? SPECIES_LATIOS : SPECIES_BUTTERFREE;
                ZeroEnemyPartyMons();
                CreateMon(gEnemyParty, first, 5, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
                Nuzlocke_OnBattleStart();
                if (!Nuzlocke_CanCatch()) gPilotResult[7] = 13;
            }
            gPilotKeys = DPAD_UP;
        }
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 160)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames == 275) gPilotShot = 22;
        if (!field && sCoastFrames >= 185 && sCoastFrames % 40 == 0)
            gPilotKeys = B_BUTTON;
        return;
    }
"""

CHECK = """
            static const u8 expected[] = {0, 1, 3, 2, 2, 2, 0, 1, 3, 2, 0, 1, 3, 2, 2};
            gSpecialVar_0x8004 = gPilotCase <= 4 ? SPECIES_BUTTERFREE :
                gPilotCase <= 6 ? SPECIES_PINSIR : gPilotCase <= 10 ?
                SPECIES_LATIOS : gPilotCase <= 14 ? SPECIES_JIRACHI : SPECIES_SCYTHER;
            gPilotResult[8] = Nuzlocke_PreviewEncounter();
            if (gPilotResult[8] != expected[gPilotCase - 1] || VarGet(VAR_TEMP_E)
                || FlagGet(FLAG_0x8FA) || FlagGet(FLAG_0x8FF))
                gPilotResult[7] = 9;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 10;
            }
"""

SETUP = """
    if (gPilotCase != 1 && gPilotCase != 7 && gPilotCase != 11)
    {
        Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
        Nuzlocke_Start();
    }
    if (gPilotCase == 3 || gPilotCase == 9 || gPilotCase == 13)
    {
        u16 species = gPilotCase == 3 ? SPECIES_BUTTERFREE :
            gPilotCase == 9 ? SPECIES_LATIOS : SPECIES_JIRACHI;
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_SET_SEEN);
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_SET_CAUGHT);
    }
    FlagSet(FLAG_0x8F9);
    GameSettings_SetLanguage(TEST_LANGUAGE);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled game copy with DEWFORD_ACTIVE unset')
    out = build / ('quota-pt' if args.ptbr else 'quota-en')
    out.mkdir(exist_ok=True)
    includes = '#include "nuzlocke.h"\n#include "event_data.h"\n#include "pokemon.h"\n'
    hook = includes + '#include "save.h"\n' + driver.HOOK
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, INPUT + marker)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, CHECK + marker)
    setup = includes + '#include "game_settings.h"\n#include "pokedex.h"\n' + driver.SETUP
    setup = setup.rstrip().removesuffix('}') + SETUP.replace(
        'TEST_LANGUAGE', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN') + '}\n'
    paths = [[pos, ('UP', *pos)] for pos in CASES]
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    for first in (1, 7, 11):
        views = {(out/f'sea-case{i}-step20.png').read_bytes() for i in range(first, first + 4)}
        if len(views) != 4:
            raise AssertionError(f'Expected four distinct prompts starting at case {first}')


if __name__ == '__main__':
    main()

