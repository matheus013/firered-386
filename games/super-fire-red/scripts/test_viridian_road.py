"""One-way mGBA geometry check from Viridian after the tutorial to Pewter.

Run with a disposable build directory. The fixture starts at (22, 8) with
Repel active and trainers defeated. This does not validate a campaign save.
"""
import sys
from pathlib import Path

from test_victory_road import driver, run_paths

CITY = "MAP_VIRIDIAN_CITY"
ROAD = "MAP_ROUTE2"
SOUTH = "MAP_ROUTE2_VIRIDIAN_FOREST_SOUTH_ENTRANCE"
NORTH = "MAP_ROUTE2_VIRIDIAN_FOREST_NORTH_ENTRANCE"
FOREST = "MAP_VIRIDIAN_FOREST"
PEWTER = "MAP_PEWTER_CITY"
DIRECTIONS = dict(U=("UP", 0, -1), D=("DOWN", 0, 1), L=("LEFT", -1, 0), R=("RIGHT", 1, 0))


def route():
    path = [(CITY, 22, 8)]
    for commands, arrival in [
        ("U8 L2 U1", (ROAD, 8, 79)),
        ("U8 R1 U4 L4 U11 R6 U3 L4 U1 L2 U1", (SOUTH, 7, 10)),
        ("U9", (FOREST, 29, 62)),
        ("U3 R1 U1 R1 U3 R8 U36 L12 D4 L4 U13 L12 D17 L4 U4 L1 U7 L1 U7", (NORTH, 7, 10)),
        ("U9", (ROAD, 5, 13)),
        ("U11 R3 U3", (PEWTER, 20, 39)),
        ("U5 L1 U8 L2", None),
    ]:
        name, x, y = path[-1][-3:]
        for command in commands.split():
            key, dx, dy = DIRECTIONS[command[0]]
            for _ in range(int(command[1:])):
                x, y = x + dx, y + dy
                path.append((key, name, x, y))
        if arrival:
            path[-1] = (key, *arrival)
    return path


if __name__ == "__main__":
    build = Path(sys.argv[1])
    (build / 'road').mkdir(exist_ok=True)
    path = route()
    setup = driver.SETUP
    try:
        driver.SETUP = driver.replace_once(setup, 'trainer = TRAINER_HOENN_CALVIN', 'trainer = 1')
        run_paths(build, build / 'road', [path], checkpoints=True, timeout=420)
    finally:
        driver.SETUP = setup
    print(f'Viridian to Pewter only, {len(path) - 1} movement inputs')

