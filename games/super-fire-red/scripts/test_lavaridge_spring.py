"""Walk through Lavaridge Center to the hot spring and return to the street."""
from pathlib import Path
from argparse import ArgumentParser
import test_dewford_journey as driver
from test_victory_road import run_paths

CITY = 'MAP_HOENN_LAVARIDGE_TOWN'
CENTER = CITY+'_POKEMON_CENTER_1F'


def path(baseline):
    start = (CITY,9,7)
    steps = [start,('UP',CENTER,7,8)]

    def walk(keys):
        for key in keys:
            _, area, x, y = steps[-1]
            btn,a,b = {'U':('UP',0,-1),'D':('DOWN',0,1),
                       'L':('LEFT',-1,0),'R':('RIGHT',1,0)}[key]
            steps.append((btn,area,x+a,y+b))

    walk('UULLLLUUULLU')
    if baseline:
        return steps
    steps.append(('UP',CITY,9,2))
    walk('ULLLDDLLRRUURRRD')
    steps.append(('DOWN',CENTER,1,2))
    walk('DRRDDDRRRRDD')
    steps.append(('DOWN',*start))
    return steps


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build/'spring'
    out.mkdir(exist_ok=True)
    run_paths(build,out,[path(args.baseline)])
