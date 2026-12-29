"""Check regional clues, quest reminders and 509/510 EV guidance in disposable mGBA builds."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_distress_call import POWER, HIGH, LOW
from test_dispatch import DESK
from test_mr_pokemon import ROOM
from test_victory_road import run_paths

TOWER = "MAP_JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY"
EFFORT = [
    ("MAP_HOENN_FALLARBOR_TOWN_BATTLE_TENT_LOBBY", 1, 6),
    ("MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_2F", 10, 6),
    ("MAP_HOENN_SLATEPORT_CITY_BATTLE_TENT_LOBBY", 1, 6),
    ("MAP_HOENN_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_1F", 6, 5),
    ("MAP_HOENN_VERDANTURF_TOWN_BATTLE_TENT_LOBBY", 1, 6),
    (TOWER, 1, 6),
]
CASES = [(TOWER, 9, 7), POWER, HIGH, LOW, DESK]
CASES += [("MAP_JOHTO_ECRUTEAK_CITY", 22, 43)] * 4 + [(ROOM, 5, 5)] * 4
CASES += [p for p in EFFORT for _ in range(2)]
SETUP = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    VarSet(VAR_JOHTO_STORY, 4);
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x40F8, gPilotCase >= 6 && gPilotCase <= 9 ? gPilotCase - 6 : 3);
    VarSet(VAR_0x40FD, 3);
    VarSet(VAR_0x40CC, 2);
    VarSet(VAR_0x40FE, gPilotCase >= 10 && gPilotCase <= 13 ? gPilotCase - 9 : 0);
    if (gPilotCase >= 14) {
        u8 ev = 252;
        SetMonData(&gPlayerParty[0], MON_DATA_HP_EV, &ev);
        SetMonData(&gPlayerParty[0], MON_DATA_ATK_EV, &ev);
        ev = 5 + gPilotCase % 2;
        SetMonData(&gPlayerParty[0], MON_DATA_DEF_EV, &ev);
    }
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
INPUT = """
    if (sCoastIndex == sStops[gPilotCase] - 1) {
        if (sCoastFrames == 90) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 120) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200) {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames == 300) gPilotShot = 22;
        if (!field && (sCoastFrames == 220 || (sCoastFrames > 310 && sCoastFrames % 20 == 0)))
            gPilotKeys = B_BUTTON;
        if (sCoastFrames < 460 || !field) return;
        if ((gPilotCase == 3 || gPilotCase == 4) && VarGet(VAR_0x40CC) != 3)
            gPilotResult[7] = 6;
        if (gPilotCase >= 10 && gPilotCase <= 13 && VarGet(VAR_0x40FE) != gPilotCase - 9)
            gPilotResult[7] = 5;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--ptbr", action="store_true")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable compiled copy with DEWFORD_ACTIVE unset")
    out = build / "locale-clues"
    out.mkdir(exist_ok=True)
    paths = [[p, ("UP", *p)] for p in CASES]
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix("}") + SETUP
    if args.ptbr:
        setup += "    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n"
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup + "}\n"):
        run_paths(build, out, paths, baseline=args.baseline)
    if not args.baseline:
        frames = {i: (out / f"sea-case{i}-step20.png").read_bytes() for i in range(6, 26)}
        assert frames[6] != frames[9]
        assert len({frames[i] for i in range(10, 14)}) == 4
        for i in range(14, 26, 2):
            assert frames[i] != frames[i + 1], EFFORT[(i - 14) // 2]


if __name__ == "__main__":
    main()
