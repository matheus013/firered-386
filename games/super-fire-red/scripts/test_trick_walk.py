"""Walk from Route 110 to the Trick Master and back without resetting position."""
import argparse
from pathlib import Path

from test_trick_house import ROUTE, HOUSE, MAZE
from test_victory_road import run_paths
import test_dewford_journey as driver


def walk():
    path = [(ROUTE, 11, 67), ('UP', HOUSE, 5, 7)]

    def steps(keys):
        for key in keys:
            _, area, x, y = path[-1]
            direction = dict(L='LEFT', R='RIGHT', U='UP', D='DOWN')[key]
            x += (key == 'R') - (key == 'L')
            y += (key == 'D') - (key == 'U')
            path.append((direction, area, x, y))

    def reverse(keys):
        return keys[::-1].translate(str.maketrans('LRUD', 'RLDU'))

    lobby = 'LUUUUUR'
    maze = 'RRRRRRRRRRRRRUUUURUUUULLULLLUUURURRRUUUUU'
    steps(lobby)
    assert path[-1][1:] == (HOUSE, 5, 2)
    path.append(('UP', MAZE, 0, 21))
    steps(maze)
    assert path[-1][1:] == (MAZE, 13, 3)
    steps(reverse(maze))
    path.append(('DOWN', HOUSE, 5, 2))
    steps(reverse(lobby))
    path.append(('DOWN', ROUTE, 11, 67))
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / 'trick-walk'
    out.mkdir(exist_ok=True)
    path = walk()
    print(f'{len(path)-1} directional inputs')
    run_paths(build, out, [path])
