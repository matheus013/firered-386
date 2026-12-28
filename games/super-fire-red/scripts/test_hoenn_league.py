"""Walk the Hoenn League with all five battles already won in a disposable build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases


CITY = "MAP_HOENN_EVER_GRANDE_CITY"
# Interior, central column, south arrow, north threshold.
ROOMS = [
    ("POKEMON_LEAGUE_1F", 9, 11, 1),
    ("HALL5", 5, 12, 2),
    ("SIDNEYS_ROOM", 6, 13, 2),
    ("HALL1", 5, 12, 2),
    ("PHOEBES_ROOM", 6, 13, 2),
    ("HALL2", 5, 12, 2),
    ("GLACIAS_ROOM", 6, 13, 2),
    ("HALL3", 5, 12, 2),
    ("DRAKES_ROOM", 6, 13, 2),
    ("HALL4", 5, 33, 2),
    ("CHAMPIONS_ROOM", 6, 12, 2),
    ("HALL_OF_FAME", 7, 11, 4),
]
TEAM = ("ELITE_FOUR_SIDNEY", "ELITE_FOUR_PHOEBE", "ELITE_FOUR_GLACIA",
        "ELITE_FOUR_DRAKE", "LEADER_WALLACE")


def plan():
    steps = []
    for room, x, south, north in ROOMS:
        for y in range(south, north, -1):
            steps.append(("UP", "MAP" if y == south or (room == "HALL_OF_FAME" and y == 5) else "POS", CITY + "_" + room, x, y, 0))
    for room, x, south, north in reversed(ROOMS):
        first = north + 1 if room != "HALL_OF_FAME" else north + 2
        for y in range(first, south + 1):
            steps.append(("DOWN", "MAP" if y == first else "POS", CITY + "_" + room, x, y, 0))
    steps.append(("DOWN", "MAP", CITY, 18, 6, 0))
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable GBA build with DEWFORD_ACTIVE unset")
    out = build / "league"
    out.mkdir(exist_ok=True)
    flags = "\n".join(f"        FlagSet(GetTrainerFlagId(TRAINER_{name}));" for name in TEAM)
    setup = driver.replace_once(driver.SETUP, "        EXTRA_FLAGS", flags + "\n        EXTRA_FLAGS")
    steps = plan()
    with patch.object(driver, "SETUP", setup):
        shots = driver.instrument(build, steps, (CITY, 18, 6))
    run_cases(build, out, 1)
    match = re.search(r"case=1 stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text())
    if not match:
        raise RuntimeError("Missing emulator record")
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2], "little")
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [18, 6, 0]:
        raise RuntimeError((done, list(row[2:7]), steps[done-1] if done else "start"))
    for i in range(len(shots)):
        if not (out / f"sea-case1-step{i}.png").stat().st_size:
            raise RuntimeError(f"Missing capture {i}")
    print("PASS Hoenn League round trip", len(steps), "inputs", len(shots), "captures")


if __name__ == "__main__":
    main()
