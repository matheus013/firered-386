"""Traverse Goldenrod Gym from the street in both switch orders and test the lock."""
import argparse
from unittest.mock import patch
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

CITY = 'MAP_JOHTO_GOLDENROD_CITY'
GYM = CITY+'_GYM'
START = (CITY,39,14)
DIRECTIONS = {'U':('UP',0,-1),'D':('DOWN',0,1),'R':('RIGHT',1,0),'L':('LEFT',-1,0)}
WEST = 'UUUULULUUUUUUUUUU'
EAST = 'RRRRRRRURRRDRRRUURRRRUUUUUUUUUU'
ACROSS = 'RRURRRRRRRRRRRRRRRDRDDDR'
TO_GATE = 'LLLDLDDRDRDDDLLDLLUUUUUUULLLLL'
BYPASS = 'RRRRRRRURRRDRRRUURRRRUUUUUUUUULLLLDDRDRDDDLLDLLUUUUUUULLLLL'


def reverse(keys):
    return keys[::-1].translate(str.maketrans('UDLR','DURL'))


def walk(keys):
    x,y = 9,22
    path = [START,('UP',GYM,x,y)]
    for key in keys:
        button,dx,dy = DIRECTIONS[key]
        x,y = x+dx,y+dy
        path.append((button,GYM,x,y))
    return path


def cases(before):
    result = []
    for keys in (WEST+ACROSS+TO_GATE, EAST+reverse(ACROSS)+ACROSS+TO_GATE):
        path = walk(keys+'UU'+'DD'+reverse(BYPASS))
        assert path[len(keys)+3][2:] == (15,9)
        assert path[-1][2:] == (9,22)
        result.append(path+[('DOWN',*START)])
    if not before:
        result.append(walk(BYPASS))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('rose-before' if args.baseline else 'rose-after')
    out.mkdir(exist_ok=True)
    # Check the real collision map after each plate, including repeat visits.
    hook = driver.HOOK
    if not args.baseline:
        marker = '        if (step->shot) gPilotShot = step->shot;'
        verify = """
        if (group == MAP_GROUP(MAP_JOHTO_GOLDENROD_CITY_GYM)
            && map == MAP_NUM(MAP_JOHTO_GOLDENROD_CITY_GYM))
        {
            bool8 west = VarGet(VAR_TEMP_2) == 1;
            bool8 east = VarGet(VAR_TEMP_3) == 1;
            if (!!MapGridGetCollisionAt(15+MAP_OFFSET,10+MAP_OFFSET) != !west
                || !!MapGridGetCollisionAt(15+MAP_OFFSET,9+MAP_OFFSET) != !east
                || (x == 7 && y == 7 && !west)
                || (x == 26 && y == 10 && !east)
                || (gPilotCase == 3 && (west || east)))
                gPilotResult[7] = 9;
        }
"""
        hook = '#include "event_data.h"\\n#include "fieldmap.h"\\n' + driver.replace_once(hook,marker,verify+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,cases(args.baseline),baseline=args.baseline)
