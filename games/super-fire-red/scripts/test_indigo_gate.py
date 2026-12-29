"""Exercise both sides of the Johto League passage and reject incomplete records."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

GATE = ("MAP_JOHTO_RECEPTION_GATE", 10, 3)
LEAGUE = ("MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F", 7, 15)
SETUP = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    VarSet(VAR_JOHTO_STORY, 3);
    if (gPilotCase == 3) FlagClear(GetTrainerFlagId(TRAINER_JOHTO_CLAIR));
    if (gPilotCase == 4) FlagClear(FLAG_SYS_GAME_CLEAR);
    if (gPilotCase == 5) VarSet(VAR_JOHTO_STORY, 2);
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
"""
INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 550)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 190)
        {
            if (field) gPilotResult[7] = 9;
            gPilotShot = 21;
        }
        if (sCoastFrames == 215) gPilotKeys = gPilotCase >= 6 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames >= 330 && !field && sCoastFrames % 20 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable build")
    out = build / "indigo-gate"
    out.mkdir(exist_ok=True)
    paths = [[GATE, ("UP", *LEAGUE)], [LEAGUE, ("UP", *GATE)]]
    paths += [[start, ("UP", *start)] for start in [GATE]*4 + [LEAGUE]]
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix("}") + SETUP + "}\n"
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        run_paths(build, out, paths)


if __name__ == "__main__":
    main()
