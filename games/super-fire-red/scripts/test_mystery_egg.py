"""Check the mystery egg research in both regions and a reload after the prize."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_story_hints import ELM, BIRCH
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

HOST = ('MAP_JOHTO_ROUTE30_MR_POKEMONS_HOUSE', 5, 5)
SCENES = (HOST, ELM, BIRCH, BIRCH, ELM, ELM, HOST, HOST, ELM, BIRCH, ELM, HOST)
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 1100)
    {
        if (sCoastFrames == 50) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 75) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 225) gPilotShot = 20;
        if (sCoastFrames == 240 && (gPilotCase == 1 || gPilotCase == 2 || gPilotCase == 3 || gPilotCase == 5 || gPilotCase == 7 || gPilotCase == 9 || gPilotCase == 10 || gPilotCase == 12)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 490) gPilotShot = 21;
        if (!field && sCoastFrames >= 520 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    {
        static const u8 initial[] = {0,1,2,2,3,4,0,0,3,2,3,4};
        VarSet(VAR_JOHTO_STORY, gPilotCase == 7 ? 2 : 3);
        VarSet(VAR_HOENN_STORY, gPilotCase == 10 ? 3 : 4);
        VarSet(VAR_0x40FE, initial[gPilotCase-1]);
        if (gPilotCase == 9)
        {
            int i;
            for (i = 1; i < PARTY_SIZE; ++i)
                gPlayerParty[i] = gPlayerParty[0];
            CalculatePlayerPartyCount();
        }
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""
CHECK = """
            static const u8 states[] = {1,2,3,2,4,4,0,0,3,2,3,4};
            bool8 hasEgg = gPilotCase == 5 || gPilotCase == 6;
            gPilotResult[8] = VarGet(VAR_0x40FE);
            gPilotResult[9] = gPlayerPartyCount;
            if (gPilotResult[8] != states[gPilotCase-1] || gPlayerPartyCount != (hasEgg ? 2 : gPilotCase == 9 ? 6 : 1))
                gPilotResult[7] = 15;
            if (hasEgg && (!GetMonData(&gPlayerParty[1], MON_DATA_IS_EGG) || GetMonData(&gPlayerParty[1], MON_DATA_SPECIES) != SPECIES_TOGEPI))
                gPilotResult[7] = 16;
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
    out = build / ('story74pre' if args.before else 'story74pt' if args.ptbr else 'story74en')
    out.mkdir(exist_ok=True)
    hook = '#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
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
        run_paths(build, out, [[start] for start in (SCENES[:5] if args.before else SCENES)])


if __name__ == '__main__':
    main()
