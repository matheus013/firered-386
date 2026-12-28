"""Ride from Goldenrod to Saffron and back, verify cancellation and progression locks."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_rustboro_interiors import Walk, TALK
from test_victory_road import run_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable build with DEWFORD_ACTIVE unset")
    city = "MAP_JOHTO_GOLDENROD_CITY"
    walk = Walk(24, 22, city+"_TRAIN_STATION", (7, 9), city)
    out = build / ("station-before" if args.baseline else "station-after")
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build, out, [[walk.start]], True)
        return
    walk.go("U5 R1")
    walk.inspect("RIGHT")
    walk.go("L1 U1")
    walk.inspect()
    # Decline, then board from the same position.
    gate = "MAP_ROUTE5_SOUTH_ENTRANCE"
    saffron = "MAP_SAFFRON_CITY"
    walk.actions.append((len(walk.path), 1))
    walk.path.append(("UP", gate, 4, 7))
    walk.go("D2")
    walk.path.extend([("DOWN", saffron, 34, 6), ("UP", gate, 4, 8)])
    walk.go("U1")
    walk.inspect("RIGHT")
    walk.actions.append((len(walk.path), 1))
    walk.path.append(("RIGHT", city+"_TRAIN_STATION", 7, 3))
    walk.go("D6")
    walk.leave()
    blocked = Walk(34, 6, gate, (4, 8), saffron)
    blocked.go("U1")
    blocked.inspect("RIGHT", answer=1)
    blocked.go("D2")
    blocked.leave()
    cases = [walk, walk, blocked, blocked]
    visits = []
    for case in cases:
        rows = ["{0,0}"] * len(case.path)
        for number, (step, answer) in enumerate(case.actions, 121):
            rows[step] = f"{{{number},{answer}}}"
        visits.extend(rows)
    table = "static const struct {u8 shot, answer;} sVisit[] = {" + ",".join(visits) + "};\n"
    anchor = "    if (arrived && field && surf == step->surfing)"
    # The train has a black-screen transition instead of a second dialogue.
    boarding = driver.replace_once(TALK, "sCoastFrames == 270 && answer", "sCoastFrames == 270 && answer == 2")
    hook = driver.replace_once(driver.HOOK, anchor, boarding + anchor)
    hook = hook.replace("void CoastTick(void)\n{", table + "void CoastTick(void)\n{")
    setup = '#include "game_settings.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = driver.replace_once(setup, "    WarpIntoMap();", """
    WarpIntoMap();
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    if (gPilotCase != 3) FlagSet(FLAG_SYS_GAME_CLEAR);
    GameSettings_SetLanguage(gPilotCase == 1 ? GAME_LANGUAGE_EN : GAME_LANGUAGE_PTBR);""")
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        run_paths(build, out, [case.path for case in cases])
    assert (out/"sea-case3-step120.png").read_bytes() != (out/"sea-case4-step120.png").read_bytes()
    for shot in (120, 121, 122, 123, 124):
        assert (out/f"sea-case1-step{shot}.png").read_bytes() != (out/f"sea-case2-step{shot}.png").read_bytes()


if __name__ == "__main__":
    main()
