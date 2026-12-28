"""Test individual landmark doors and stair pairs in disposable mGBA builds."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_victory_road import run_paths

R = 'MAP_HOENN_RUSTBORO_CITY'
S = 'MAP_HOENN_SLATEPORT_CITY'
L = 'MAP_HOENN_LILYCOVE_CITY'
DEV = R+'_DEVON_CORP_'
SEA = S+'_OCEANIC_MUSEUM_'
ART = L+'_LILYCOVE_MUSEUM_'
SHOP = L+'_DEPARTMENT_STORE_'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build/'landmarks'
    out.mkdir(exist_ok=True)
    paths = []
    for city,x,y,base,a,b,n in [(R,11,16,DEV,5,8,2),(S,30,27,SEA,9,8,2),
                                (L,11,6,ART,9,13,2),(L,27,7,SHOP,8,7,1)]:
        for dx in range(n):
            start = city,x+dx,y
            paths.append([start,('UP',base+'1F',a+dx,b),('DOWN',*start)])
    if args.baseline:
        run_paths(build,out,[[p[0]] for p in paths],True)
        return
    for base,xs in [(DEV,[14,2]),(SEA,[6]),(ART,[16]),(SHOP,[16,13,16,13,16])]:
        for i,x in enumerate(xs,1):
            start = base+str(i)+'F',x,2
            top = base+str(i+1)+'F',13 if base==ART else x,2
            if i==5:
                top = SHOP+'ROOFTOP',13,4
            paths.append([start,('UP',*top),('UP',*start)])
    run_paths(build,out,paths)


if __name__ == '__main__':
    main()
