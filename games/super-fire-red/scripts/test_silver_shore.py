"""Check both lake shorelines and camp lighting with prepared story markers."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_goldenrod_store import walk
from test_victory_road import run_paths

LAKE = "MAP_JOHTO_LAKE_OF_RAGE"
ROUTE = "MAP_JOHTO_ROUTE43"
SUMMIT = "MAP_JOHTO_MT_SILVER_SUMMIT"
INPUT = """
    if (gPilotCase == 3 && sCoastFrames < 1100)
    {
        u16 t = sCoastFrames % 550;
        if (t == 45) gPilotKeys = DPAD_UP;
        if (t == 75 || t == 270) gPilotKeys = A_BUTTON;
        if (t == 490)
        {
            gPilotShot = sCoastFrames < 550 ? 21 : 22;
            if (VarGet(VAR_TEMP_E) != (sCoastFrames < 550 ? 1 : 0))
                gPilotResult[7] = 4;
        }
        return;
    }
"""


def shore(dry):
    steps = [(ROUTE, 18, 0), ("UP", LAKE, 34, 46)]
    count = 16 if dry else 11
    walk(steps, "U" * count + "D" * count)
    steps.append(("DOWN", ROUTE, 18, 0))
    return steps


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable build")
    out = build / "shore"
    out.mkdir(exist_ok=True)
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = driver.SETUP.rstrip().removesuffix('}') + """
    VarSet(VAR_0x402E, gPilotCase == 2);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
}
"""
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        run_paths(build, out, [shore(False), shore(True), [(SUMMIT, 12, 6)]])
