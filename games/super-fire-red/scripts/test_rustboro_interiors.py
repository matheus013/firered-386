"""Round trips from Rustboro streets into all apartments and the school."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

CITY = 'MAP_HOENN_RUSTBORO_CITY'
F1, F2, SCHOOL = (CITY+'_'+tag for tag in ('FLAT1_', 'FLAT2_', 'POKEMON_SCHOOL'))


class Walk:
    def __init__(self, x, y, room, mat, city=CITY):
        self.start = city,x,y
        self.path = [self.start, ('UP',room,*mat)]
        self.actions = []

    def go(self, commands):
        _,area,x,y = self.path[-1]
        for cmd in commands.split():
            key,dx,dy = dict(U=('UP',0,-1), D=('DOWN',0,1), L=('LEFT',-1,0), R=('RIGHT',1,0))[cmd[0]]
            for _ in range(int(cmd[1:])):
                x,y = x+dx,y+dy
                self.path.append((key,area,x,y))

    def stairs(self, area):
        _,_,x,y = self.path[-1]
        assert y == 2
        self.path.append(('UP',area,x,2))

    def inspect(self, key='UP', answer=0):
        self.actions.append((len(self.path), answer))
        self.path.append((key,*self.path[-1][1:]))

    def leave(self):
        self.path.append(('DOWN',*self.start))


def trips():
    first = Walk(13,31,F1+'1F',(6,7))
    first.go('U1 R3 U1')
    first.inspect()
    first.go('L6 U3 L1')
    first.stairs(F1+'2F')
    first.go('L1 D4 R2')
    first.inspect('RIGHT')
    first.go('L2 U4 R1')
    first.stairs(F1+'1F')
    first.go('R5 D5')
    first.leave()

    second = Walk(5,52,F2+'1F',(2,8))
    second.go('R5 U3 R1')
    second.inspect()
    second.go('L1 D3 L4 U6')
    second.stairs(F2+'2F')
    second.go('D6 R4 U4')
    second.inspect()
    second.go('D4 L6 U6')
    second.stairs(F2+'3F')
    second.go('D6 R6 U4')
    second.inspect()
    second.go('D4 L6 U6')
    second.stairs(F2+'2F')
    second.go('R2')
    second.stairs(F2+'1F')
    second.go('D6')
    second.leave()

    school = Walk(27,35,SCHOOL,(5,10))
    school.go('U4 L2')
    school.inspect()
    school.go('R1 U3 R1')
    school.inspect()
    school.go('L1 D3 R3')
    school.inspect('RIGHT')
    school.go('U2 R1')
    school.inspect(answer=1)
    school.inspect(answer=2)
    school.go('L1 D6 L1')
    school.leave()
    return first,second,school


TALK = """
    if (sVisit[sCoastIndex].shot && sCoastFrames <= 340)
    {
        u8 answer = sVisit[sCoastIndex].answer;
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 140)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sVisit[sCoastIndex].shot;
        }
        if (sCoastFrames == 155 && answer == 2) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 175 && answer) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 270 && answer)
        {
            if (field) gPilotResult[7] = 5;
            gPilotShot = sVisit[sCoastIndex].shot + 6;
        }
        if (sCoastFrames >= 285 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--ptbr',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'rustboro'
    out.mkdir(exist_ok=True)
    walks = trips()
    if args.baseline:
        run_paths(build,out,[[w.start] for w in walks], True)
        return
    paths, visits = [], []
    for w in walks:
        paths.append(w.path)
        start = len(visits)
        visits.extend(['{0,0}']*len(w.path))
        for i,(step, answer) in enumerate(w.actions):
            shot = 121+i
            assert len(w.path) < shot < 240
            visits[start+step] = f'{{{shot},{answer}}}'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = ('static const struct {u8 shot, answer;} sVisit[] = {' + ','.join(visits) + '};\n')
    hook = driver.replace_once(driver.HOOK, anchor, TALK+anchor).replace('void CoastTick(void)\n{',hook+'void CoastTick(void)\n{')
    init = '    WarpIntoMap();\n    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;'
    if args.ptbr:
        init += '\n    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);'
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();',init)
    with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
