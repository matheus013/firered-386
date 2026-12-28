"""Enter the Goldenrod station, talk to both staff and return on foot."""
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
    walk.go("D6")
    walk.leave()
    visits = ["{0,0}"] * len(walk.path)
    for number, (step, _) in enumerate(walk.actions, 121):
        visits[step] = f"{{{number},0}}"
    table = "static const struct {u8 shot, answer;} sVisit[] = {" + ",".join(visits*2) + "};\n"
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = driver.replace_once(driver.HOOK, anchor, TALK+anchor)
    hook = hook.replace("void CoastTick(void)\n{", table + "void CoastTick(void)\n{")
    setup = '#include "game_settings.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = driver.replace_once(setup, "    WarpIntoMap();", """
    WarpIntoMap();
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(gPilotCase == 1 ? GAME_LANGUAGE_EN : GAME_LANGUAGE_PTBR);""")
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        run_paths(build, out, [walk.path]*2)
    for shot in (120, 121):
        assert (out/f"sea-case1-step{shot}.png").read_bytes() != (out/f"sea-case2-step{shot}.png").read_bytes()


if __name__ == "__main__":
    main()
