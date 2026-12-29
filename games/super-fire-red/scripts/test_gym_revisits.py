"""Capture 16 Gym revisits and four League desk states in a disposable mGBA build."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_gym_battles import GYMS
from test_hoenn_league import TEAM
from test_victory_road import run_paths

JOHTO = [
    ("MAP_JOHTO_VIOLET_CITY_GYM", 9, 5),
    ("MAP_JOHTO_AZALEA_TOWN_GYM", 11, 7),
    ("MAP_JOHTO_GOLDENROD_CITY_GYM", 15, 9),
    ("MAP_JOHTO_ECRUTEAK_CITY_GYM", 5, 5),
    ("MAP_JOHTO_CIANWOOD_CITY_GYM", 11, 3),
    ("MAP_JOHTO_OLIVINE_CITY_GYM", 8, 5),
    ("MAP_JOHTO_MAHOGANY_TOWN_GYM", 12, 5),
    ("MAP_JOHTO_BLACKTHORN_CITY_GYM", 20, 7),
]
DESK = ("MAP_HOENN_EVER_GRANDE_CITY_POKEMON_LEAGUE_1F", 7, 10)
SETUP = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    VarSet(VAR_HOENN_STORY, gPilotCase == 20 ? 18 : 17);
    if (gPilotCase == 21) VarSet(VAR_0x40F8, 3);
    if (gPilotCase == 17) FlagClear(GetTrainerFlagId(TRAINER_LEADER_BRAWLY));
    if (gPilotCase == 18) FlagClear(GetTrainerFlagId(TRAINER_LEADER_WALLACE));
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
        if (!field && sCoastFrames > 210 && sCoastFrames % 20 == 0)
            gPilotKeys = B_BUTTON;
        if (sCoastFrames < 360 || !field) return;
        if (VarGet(VAR_HOENN_STORY) != (gPilotCase == 20 ? 18 : 17))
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
    out = build / "gym-revisits"
    out.mkdir(exist_ok=True)
    paths = [[p, ("UP", *p)] for p in JOHTO + [gym[:3] for gym in GYMS] + [DESK] * 4 + [JOHTO[5]]]
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    wins = [str(gym[3]) for gym in GYMS] + ["TRAINER_" + trainer for trainer in TEAM]
    wins += ["TRAINER_JOHTO_" + name for name in "FALKNER BUGSY WHITNEY MORTY CHUCK JASMINE PRYCE CLAIR".split()]
    flags = "".join(f"    FlagSet(GetTrainerFlagId({trainer}));\n" for trainer in wins)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix("}") + flags + SETUP
    if args.ptbr:
        setup += "    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n"
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup + "}\n"):
        run_paths(build, out, paths, baseline=args.baseline)
    if not args.baseline:
        assert (out / "sea-case6-step20.png").read_bytes() != (out / "sea-case21-step20.png").read_bytes()
        assert len({(out / f"sea-case{i}-step20.png").read_bytes() for i in range(17, 21)}) == 4


if __name__ == "__main__":
    main()
