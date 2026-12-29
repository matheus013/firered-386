"""Exercise both sides of the Kanto crossings and reject incomplete records."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

WEST = ("MAP_JOHTO_RECEPTION_GATE", 9, 9)
EAST = ("MAP_JOHTO_RECEPTION_GATE", 12, 9)
ROUTE = ("MAP_ROUTE22_NORTH_ENTRANCE", 5, 7)
CAVE = ("MAP_VICTORY_ROAD_2F", 4, 9)
SETUP = """
    if (gPilotCase != 5) FlagSet(FLAG_SYS_GAME_CLEAR);
    else FlagClear(FLAG_SYS_GAME_CLEAR);
    VarSet(VAR_JOHTO_STORY, gPilotCase == 6 ? 2 : 3);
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
        if (sCoastFrames == 215) gPilotKeys = gPilotCase >= 7 ? B_BUTTON : A_BUTTON;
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
    out = build / "kanto-crossings"
    out.mkdir(exist_ok=True)
    paths = [[start, ("UP", *dest)] for start, dest in
             [(WEST, ROUTE), (ROUTE, WEST), (EAST, CAVE), (CAVE, EAST),
              (ROUTE, ROUTE), (CAVE, CAVE), (WEST, WEST), (EAST, EAST)]]
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix("}") + SETUP + "}\n"
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        run_paths(build, out, paths)


if __name__ == "__main__":
    main()
