"""Prepared mGBA checks for the optional Slateport fight and original clue path."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

SAILOR = ('MAP_HOENN_SLATEPORT_CITY', 38, 41)
PILOT = ('MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_2F', 1, 9)

PREP = """
    {
        static const u8 initial[] = {0,1,2,3,4,5,6,5};
        VarSet(VAR_SLATEPORT_BULLETIN, initial[gPilotCase-1]);
        VarSet(VAR_HOENN_STORY, 19);
        VarSet(VAR_0x40FD, 3);
        FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
        FlagSet(FLAG_SYS_GAME_CLEAR);
        move = MOVE_THUNDERBOLT;
        SetMonData(&gPlayerParty[0], MON_DATA_MOVE1, &move);
        gSaveBlock2Ptr->optionsBattleSceneOff = TRUE;
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""

BATTLE = """
    if (gMain.inBattle)
    {
        u16 species = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES);
        gPilotResult[11] = species == SPECIES_SHARPEDO && GetMonData(&gEnemyParty[0], MON_DATA_LEVEL) == 80;
        gPilotResult[13] = 1;
        if (++sCoastFrames == 1100) gPilotShot = 21;
        gPilotKeys = (sCoastFrames % 12) == 0 ? A_BUTTON : 0;
        return;
    }
    if (gPilotResult[13])
    {
        gPilotResult[12] = gBattleOutcome;
        sCoastFrames = 500;
        gPilotResult[13] = 0;
    }
"""

TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 1050)
    {
        if (sCoastFrames == 45) gPilotKeys = DPAD_LEFT;
        if (sCoastFrames == 75) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200) gPilotShot = 20;
        if (sCoastFrames == 240) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 380) gPilotShot = 22;
        if (sCoastFrames == 410) gPilotKeys = gPilotCase == 3 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 730) gPilotShot = 23;
        if (!field && sCoastFrames > 740 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""

CHECK = """
            static const u8 expected[] = {0,5,2,5,5,5,6,6};
            bool8 fight = gPilotCase == 2 || gPilotCase == 4 || gPilotCase == 5;
            gPilotResult[8] = VarGet(VAR_SLATEPORT_BULLETIN);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_MAX_REPEL);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != (gPilotCase == 8 ? 2 : 0) ||
                gPilotResult[11] != fight ||
                (fight && gPilotResult[12] != B_OUTCOME_WON))
                gPilotResult[7] = 15;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build / ('guard82pt' if args.ptbr else 'guard82en')
    out.mkdir(exist_ok=True)
    hook = '#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    marker = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook += driver.replace_once(driver.HOOK, marker, BATTLE + marker)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, CHECK + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, TALK + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[SAILOR]] * 7 + [[PILOT]])


if __name__ == '__main__':
    main()
