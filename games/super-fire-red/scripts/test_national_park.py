"""Walk across the park from Route 35 to Route 36 and back via both halls."""
import argparse
from pathlib import Path

import test_dewford_journey as driver
from test_goldenrod_store import walk
from test_victory_road import run_paths

GATE = "MAP_JOHTO_GATE_NATIONAL_PARK"
PARK = "MAP_JOHTO_NATIONAL_PARK"
R35 = "MAP_JOHTO_ROUTE35"
R36 = "MAP_JOHTO_ROUTE36"


def journey():
    steps = [(R35, 17, 6), ("UP", GATE, 7, 13)]
    walk(steps, "U" * 11)
    steps.append(("UP", PARK, 15, 25))
    walk(steps, "U" * 10 + "R" * 16)
    steps.append(("RIGHT", GATE, 34, 7))
    walk(steps, "R" * 14)
    steps.extend([("RIGHT", R36, 17, 20), ("LEFT", GATE, 48, 7)])
    walk(steps, "L" * 14)
    steps.append(("LEFT", PARK, 31, 15))
    walk(steps, "L" * 15 + "D" * 10)
    steps.append(("DOWN", GATE, 7, 2))
    walk(steps, "D" * 11)
    steps.append(("DOWN", R35, 17, 6))
    return steps


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Provide a disposable compiled copy with DEWFORD_ACTIVE unset")
    out = build / "national-park"
    out.mkdir(exist_ok=True)
    run_paths(build, out, [journey()])
