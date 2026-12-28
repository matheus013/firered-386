"""Test six coastal services in a disposable compiled copy using D-pad inputs."""
import argparse
from pathlib import Path
from test_victory_road import run_paths
import test_dewford_journey as driver

DOORS = [
    ("MOSSDEEP_CITY", 28, 17, "POKEMON_CENTER_1F"),
    ("MOSSDEEP_CITY", 37, 19, "MART"),
    ("SOOTOPOLIS_CITY", 43, 32, "POKEMON_CENTER_1F"),
    ("SOOTOPOLIS_CITY", 17, 30, "MART"),
    ("PACIFIDLOG_TOWN", 8, 16, "POKEMON_CENTER_1F"),
    ("EVER_GRANDE_CITY", 27, 49, "POKEMON_CENTER_1F"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable compiled copy with DEWFORD_ACTIVE unset")
    out = build / "services"
    out.mkdir(exist_ok=True)
    paths = []
    for city, x, y, kind in DOORS:
        start = ("MAP_HOENN_" + city, x, y)
        inside = (start[0] + "_" + kind, *((4, 7) if kind == "MART" else (7, 8)))
        paths.append([start] if args.baseline else [start, ("UP", *inside), ("DOWN", *start)])
    run_paths(build, out, paths, baseline=args.baseline)


if __name__ == "__main__":
    main()
