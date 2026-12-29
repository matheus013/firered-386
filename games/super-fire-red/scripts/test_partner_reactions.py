"""Check that partner dialogue opens and releases controls in both languages."""
import argparse
from pathlib import Path
from unittest.mock import patch
import re
import test_dewford_journey as driver
from test_sea_routes import run_cases
from test_follower_flight import TOWN, STEPS

TALK = """
    if (sCoastIndex == 4 && arrived && sCoastFrames < 560)
    {
        if (sCoastFrames == 60) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 96) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 97) gPilotKeys = B_BUTTON | A_BUTTON;
        if (sCoastFrames == 300)
        {
            gPilotResult[20] = ArePlayerFieldControlsLocked();
            gPilotShot = 31;
        }
        if (sCoastFrames > 315 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build, out = args.build.resolve(), args.out.resolve()
    if build == driver.GAME or not (build/"pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable build")
    out.mkdir(exist_ok=True, parents=True)
    setup = '#include "game_settings.h"\n' + driver.SETUP.replace("    u16 move = MOVE_SURF;", """
    extern volatile u32 gPilotCase;
    u8 friendship = gPilotCase > 2 ? 220 : 70;
    u16 move = MOVE_SURF;""")
    setup = setup.replace( "    CalculatePlayerPartyCount();", """
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(gPilotCase % 2 ? GAME_LANGUAGE_EN : GAME_LANGUAGE_PTBR);
    SetMonData(&gPlayerParty[0], MON_DATA_FRIENDSHIP, &friendship);
    CalculatePlayerPartyCount();""", 1)
    marker = "    if (arrived && field && surf == step->surfing)"
    hook = driver.replace_once(driver.HOOK, marker, TALK + marker)
    steps = [(key, mode, area, x, y-2, surf) for key,mode,area,x,y,surf in STEPS]
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        driver.instrument(build, steps, (TOWN, 2, 5))
        run_cases(build, out, 4)
    records = re.findall(r"case=(\d+) stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    assert len(records) == 4
    for num, raw in records:
        row = bytes.fromhex(raw)
        assert row[20] and row[0] == 9 and row[4:8] == bytes([3,4,0,0]), (num, list(row[:21]))
    assert len({(out/f"sea-case{i}-step30.png").read_bytes() for i in range(1,5)}) == 4


if __name__ == "__main__":
    main()
