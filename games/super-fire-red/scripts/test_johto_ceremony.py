"""Exercise the real Hall of Fame entry script from prepared Johto checkpoints."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

ENTRY = ('MAP_POKEMON_LEAGUE_HALL_OF_FAME', 5, 12)
PREP = """
    {
        static const u16 leaders[] = {
            TRAINER_JOHTO_FALKNER, TRAINER_JOHTO_BUGSY,
            TRAINER_JOHTO_WHITNEY, TRAINER_JOHTO_MORTY,
            TRAINER_JOHTO_CHUCK, TRAINER_JOHTO_JASMINE,
            TRAINER_JOHTO_PRYCE, TRAINER_JOHTO_CLAIR,
        };
        u8 i;
        for (i = 0; i < ARRAY_COUNT(leaders); i++)
        {
            if (gPilotCase == i + 2 || gPilotCase == 10)
                FlagClear(GetTrainerFlagId(leaders[i]));
            else
                FlagSet(GetTrainerFlagId(leaders[i]));
        }
        if (gPilotCase == 11)
            FlagClear(FLAG_SYS_GAME_CLEAR);
        else
            FlagSet(FLAG_SYS_GAME_CLEAR);
        VarSet(VAR_JOHTO_STORY, gPilotCase == 12 ? 2 : gPilotCase == 13 ? 4 : 3);
        FlagSet(FLAG_HIDE_POSTGAME_GOSSIPERS);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""

# Oak's event locks controls. The first command after JohtoLeague_Record
# clears this flag, so even negative tests must actually finish the dialog.
OBSERVE = """
    gPilotKeys = sCoastFrames % 10 == 0 ? A_BUTTON : 0;
    if (FlagGet(FLAG_HIDE_POSTGAME_GOSSIPERS))
        return;
    gPilotResult[8] = VarGet(VAR_JOHTO_STORY);
    if (VarGet(VAR_TEMP_1) != 1 || x != 5 || y != 4 ||
        group != step->group || map != step->map ||
        gPilotResult[8] != (gPilotCase == 12 ? 2 : gPilotCase == 1 || gPilotCase == 13 ? 4 : 3))
        gPilotResult[7] = 9;
    gPilotResult[0] = sCoastIndex + 1;
    gPilotShot = 1;
    gPilotStage = 3;
    return;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / 'johto-ceremony'
    out.mkdir(exist_ok=True)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, marker, OBSERVE + marker)
    setup = driver.SETUP.rstrip().removesuffix('}') + PREP + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[ENTRY]] * 13)


if __name__ == '__main__':
    main()
