"""Exercise all four Alph chambers, their rear doors and drops into the basement."""
import argparse
from pathlib import Path
import test_dewford_journey as driver
from test_alph import walk, ALPH, HALL
from test_victory_road import run_paths

CHAMBER = 'MAP_JOHTO_RUINS_OF_ALPH_PUZZLE_AND_REWARD_CHAMBERS'
# Street, chamber, writing room, landing, route to hole, basement, route to exit.
ROUTES = [
    ((28,12),(20,9),4,(5,2),'R12 D8',(21,6),'L12 D2 R11 D6 L5 D2'),
    ((5,24),(4,9),1,(10,6),'R7 D8',(5,6),'R4 D2 R11 D6 L5 D2'),
    ((7,41),(4,26),3,(10,6),'R7 D4',(5,23),'U3 R3 U4 R7'),
    ((34,43),(20,26),2,(9,5),'R8 D5',(21,23),'U3 L12 U4 R6'),
]


def cases():
    trials, returns = [], []
    for street,(x,y),n,landing,to_hole,basement,to_exit in ROUTES:
        steps = [(ALPH,*street),('UP',CHAMBER,x,y)]
        walk(steps,'U3 L2 U4 R3')
        steps.append(('UP',CHAMBER,x,y+34))
        back = steps + [('DOWN',CHAMBER,x+1,y-7)]
        walk(back,'L3 D4 R2 D3')
        returns.append(back+[('DOWN',ALPH,*street)])
        walk(steps,'U7')
        steps[-1] = ('UP','MAP_JOHTO_RUINS_OF_ALPH_WORDS_ROOM'+str(n),*landing)
        walk(steps,to_hole)
        steps[-1] = ('DOWN',HALL,*basement)
        walk(steps,to_exit)
        steps[-1] = (steps[-1][0],ALPH,21,22)
        trials.append(steps)
    return trials + returns


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'chambers'
    out.mkdir(exist_ok=True)
    run_paths(build,out,cases())
