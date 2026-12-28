"""Sail from Slateport, walk to Mew, return to the harbor, and check the ferry."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

PORT = 'MAP_HOENN_SLATEPORT_CITY_HARBOR'
ISLAND = 'MAP_HOENN_FARAWAY_ISLAND_ENTRANCE'
GROVE = 'MAP_HOENN_FARAWAY_ISLAND_INTERIOR'
KEYS = {'L':('LEFT',-1,0), 'R':('RIGHT',1,0), 'U':('UP',0,-1), 'D':('DOWN',0,1)}
TRAIL = 'URRUUUUUUUURUUURUUUUUULLDDDLDDDLDDDLLUUUULUUUUUUULUUURRRRRURUUULLLLLLUUUURRRRRRDRDRRRRRRUU'


def route():
    path = [(PORT,16,12),('UP',ISLAND,13,38)]
    x, y = 13, 38
    for char in TRAIL:
        key, dx, dy = KEYS[char]
        x, y = x+dx, y+dy
        path.append((key, ISLAND, x, y))
    assert (x,y) == (22,7)
    path[-1] = ('UP',GROVE,12,19)
    path += [('UP',GROVE,12,18), ('UP',GROVE,12,17), ('RIGHT',GROVE,13,17),
             ('LEFT',GROVE,12,17), ('DOWN',GROVE,12,18), ('DOWN',GROVE,12,19),
             ('DOWN',ISLAND,22,8)]
    y = 8
    for char in TRAIL[-2::-1].translate(str.maketrans('UDLR','DURL')):
        key, dx, dy = KEYS[char]
        x, y = x+dx, y+dy
        path.append((key, ISLAND, x, y))
    path.append(('DOWN',PORT,16,12))
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build')
    out = build/'faraway'
    out.mkdir(exist_ok=True)
    path = route()
    setup = driver.replace_once(driver.SETUP, '    WarpIntoMap();',
        '    WarpIntoMap();\n    VarSet(VAR_0x406D,1);\n    FlagSet(FLAG_SYS_GAME_CLEAR);')
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, """
    if (!arrived && (sCoastIndex == 1 || sCoastIndex == ARRAY_COUNT(sCoastSteps)-1))
    {
        if (sCoastFrames < 10) gPilotKeys = step->keys;
        if (sCoastFrames > 30 && sCoastFrames % 20 == 0) gPilotKeys = A_BUTTON;
        return;
    }
""" + anchor)
    with patch.object(driver, 'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,[path])
    print('PASS',len(path)-1,'ferry and walking inputs')
