"""Read the Johto sign and check Fuchsia admission with exact / insufficient funds."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

SIGN = ("MAP_JOHTO_SAFARI_ZONE_GATE_SAFARI_ZONE_ENTRANCE", 9, 3)
DESK = ("MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE", 4, 4)
PATHS = [[SIGN, ("LEFT", *SIGN)],
         [DESK, ("UP", "MAP_SAFARI_ZONE_CENTER", 26, 30)],
         [DESK, ("UP", *DESK)]]

TALK = """
    if (sCoastIndex == sStops[gPilotCase] - 1)
    {
        if (gPilotCase == 1)
        {
            if (sCoastFrames == 45) gPilotKeys = DPAD_LEFT;
            if (sCoastFrames == 85) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 180 && field) gPilotResult[7] = 8;
            if (sCoastFrames == 180 || sCoastFrames == 320)
                gPilotShot = sCoastFrames == 180 ? 21 : 22;
            if (sCoastFrames >= 200 && sCoastFrames % 40 == 0) gPilotKeys = B_BUTTON;
            if (!field || sCoastFrames < 410) return;
        }
        else if (!arrived || !field || sCoastFrames < 100)
        {
            if (sCoastFrames < 20) gPilotKeys = DPAD_UP;
            if (sCoastFrames > 50 && sCoastFrames % 50 == 0) gPilotKeys = A_BUTTON;
            if (sCoastFrames % 40 == 0) gPilotShot = 21 + sCoastFrames / 40;
            if (sCoastFrames < 1650) return;
        }
        else if (gPilotCase == 2)
        {
            if (!GetSafariZoneFlag() || gNumSafariBalls != 30 || gSafariZoneStepCounter != 600
                || GetMoney(&gSaveBlock1Ptr->money) != 0)
                gPilotResult[7] = 9;
        }
        else if (GetSafariZoneFlag() || GetMoney(&gSaveBlock1Ptr->money) != 499)
            gPilotResult[7] = 10;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--ptbr", action="store_true")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/"pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable build")
    out = build/"safari-guides"
    out.mkdir(exist_ok=True)
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "safari_zone.h"\n#include "money.h"\n' + driver.replace_once(driver.HOOK, anchor, TALK + anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n' + driver.SETUP.rstrip().removesuffix("}")
    setup += """
    SetMoney(&gSaveBlock1Ptr->money, gPilotCase == 3 ? 499 : 500);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
    if args.ptbr:
        setup += "    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n"
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup + "}\n"):
        run_paths(build, out, PATHS, baseline=args.baseline)


if __name__ == "__main__":
    main()
