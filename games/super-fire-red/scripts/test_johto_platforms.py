"""Walk the two Johto gym rides and return to the street with D-pad inputs."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

AZ = 'MAP_JOHTO_AZALEA_TOWN'
BT = 'MAP_JOHTO_BLACKTHORN_CITY'
DELTAS = {'U':('UP',0,-1),'L':('LEFT',-1,0),'R':('RIGHT',1,0),'D':('DOWN',0,1)}


def trip(city,street,entry,path,rails):
    gym = city+'_GYM'
    x,y = entry
    steps = [(city,*street),('UP',gym,x,y)]
    for token in path:
        key,dx,dy = DELTAS[token]
        x,y = rails.get((x+dx,y+dy),(x+dx,y+dy))
        steps.append((key,gym,x,y))
    assert (x,y)==entry
    return steps+[('DOWN',city,*street)]


def paths():
    rails = {(6,39):(11,27),(16,23):(11,11)}
    rails.update({b:a for a,b in rails.items()})
    az = 'UUUULLLLLU'+'UUURRRRRU'+'UUUU'
    bt = 'UUU'+'LUUUUUUUUUUULUUU'+'RUUUUUUURRRRRRRRUUUUULULU'+'LLLLLLLLLLLLLUUUUUUURURRRRRRRUUU'+'UUUUUUUUU'
    def reverse(path):
        return path[::-1].translate(str.maketrans('UDLR','DURL'))
    cases = [trip(AZ,(23,25),(11,44),az+reverse(az),rails),
            trip(BT,(24,27),(20,58),bt+reverse(bt),{})]

    # Board each line from its southern mat. Step off sideways and return.
    gym = AZ+'_GYM'
    for row,stops in ((39,(11,16,6)),(23,(6,16,11))):
        for x,dest in zip((6,11,16),stops):
            dx = 1 if dest==16 else -1
            side,back = ('RIGHT','LEFT') if dx==1 else ('LEFT','RIGHT')
            cases.append([(gym,x,row+1),('UP',gym,dest,row-12),
                          (side,gym,dest+dx,row-12),(back,gym,x,row),
                          ('DOWN',gym,x,row+1)])
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build==driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('platform-pre' if args.baseline else 'platform-post')
    out.mkdir(exist_ok=True)
    trials = paths()
    if args.baseline:
        trials = [trials[0][:11],trials[1][:5]]
    hook = driver.HOOK.replace('    sCoastFrames++;','''    sCoastFrames++;
    if (!field && y==33 && x==8) gPilotShot = 221;''')
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,trials)
