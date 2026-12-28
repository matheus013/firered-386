"""Walk to the summit researcher and the Seafloor Chamber, then retrace each trail."""
import argparse
from pathlib import Path

from test_victory_road import run_paths
import test_dewford_journey as driver

TRAILS = [
    (('MAP_HOENN_MT_CHIMNEY',17,37), 'RRRRRRURRRUUUUUUUUUULLLLLLUUURRRRRUULLLLLLLLLLULULLUULLUUUUUUUUUURRR'),
    (('MAP_HOENN_SEAFLOOR_CAVERN_ROOM9',6,4), 'RRRRRRDDDDDDDDDDDDDDDDDDLDDDDLLDLDLDDLDDDDDDDDRDDRRRRRDRDRRRRDR'),
]


def paths():
    keys = {'R':('RIGHT',1,0), 'L':('LEFT',-1,0), 'U':('UP',0,-1), 'D':('DOWN',0,1)}
    for start, trail in TRAILS:
        room,x,y = start
        walk = [start]
        for d in trail + trail[::-1].translate(str.maketrans('RLUD','LRDU')):
            key,dx,dy = keys[d]
            x,y = x+dx,y+dy
            walk.append((key,room,x,y))
        yield walk


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'chimney-trails'
    out.mkdir(exist_ok=True)
    run_paths(build,out,list(paths()))
