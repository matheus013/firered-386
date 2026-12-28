"""Walk from the streets through seven Hoenn public interiors and back."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_rustboro_interiors import Walk, TALK
from test_victory_road import run_paths

TENTS = [('FALLARBOR_TOWN',8,8),('VERDANTURF_TOWN',3,8),('SLATEPORT_CITY',10,13)]


def tent(city,x,y,answer):
    town = 'MAP_HOENN_'+city
    w = Walk(x,y,town+'_BATTLE_TENT_LOBBY',(6,9),town)
    w.go('U3')
    w.inspect(answer=answer)
    w.go('L5')
    w.inspect()
    w.go('R5 D3')
    w.leave()
    return w


MAUVILLE = ('MAP_HOENN_MAUVILLE_CITY',8,14)
GOLDENROD = ('MAP_JOHTO_GOLDENROD_CITY',28,30)


def arcade(location=MAUVILLE):
    town,x,y = location
    w = Walk(x,y,town+'_GAME_CORNER',(11,10),town)
    w.go('U1 L2')
    w.inspect('LEFT')
    w.go('R4 U1')
    w.inspect('RIGHT')
    w.go('L2 D2')
    w.leave()
    return w


def coins(answer, location=MAUVILLE):
    town,x,y = location
    w = Walk(x,y,town+'_GAME_CORNER',(11,10),town)
    w.go('U6')
    w.inspect(answer=answer)
    w.go('D5 L2')
    w.inspect('LEFT')
    w.go('R2 D1')
    w.leave()
    return w


def games(answer):
    town = 'MAP_HOENN_MOSSDEEP_CITY'
    w = Walk(36,25,town+'_GAME_CORNER_1F',(5,9),town)
    w.go('U4')
    w.inspect(answer=answer)
    w.go('D4')
    w.leave()
    return w


def mystery(answer):
    town = 'MAP_HOENN_SOOTOPOLIS_CITY'
    rooms = town+'_MYSTERY_EVENTS_HOUSE_'
    w = Walk(51,37,rooms+'1F',(3,7),town)
    w.go('U2 R3')
    w.inspect()
    w.go('L3 U3')
    w.stairs(rooms+'B1F')
    w.go('D4 R3')
    w.inspect(answer=answer)
    w.go('L3 U4')
    w.stairs(rooms+'1F')
    w.go('D5')
    w.leave()
    return w


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--ptbr',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable game copy with DEWFORD_ACTIVE unset')
    out = build/'halls'
    out.mkdir(exist_ok=True)
    walks = [tent(*row,1) for row in TENTS]+[arcade(),games(1),mystery(1)]
    if args.baseline:
        run_paths(build,out,[[w.start] for w in walks],True)
        return
    walks.extend([tent(*row,2) for row in TENTS]+[games(2),mystery(2),coins(1),coins(2),coins(0)])
    walks.extend([arcade(GOLDENROD), coins(1,GOLDENROD), coins(2,GOLDENROD), coins(0,GOLDENROD)])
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
    verify = """
    if (gPilotCase >= 12 && gPilotCase != 15 && sCoastIndex == sStops[gPilotCase]-1)
    {
        u16 expected = gPilotCase % 4 == 0 ? 50 : gPilotCase % 4 == 1 ? 500 : 0;
        if (GetCoins() != expected || GetMoney(&gSaveBlock1Ptr->money) != 10000 - 20 * expected)
            gPilotResult[7] = 6;
    }
"""
    includes = '#include "coins.h"\n#include "money.h"\n'
    hook = includes + driver.replace_once(driver.HOOK, anchor, TALK+verify+anchor).replace('void CoastTick(void)\n{',hook+'void CoastTick(void)\n{')
    init = '    WarpIntoMap();\n    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;'
    init += """
    if (gPilotCase >= 12 && gPilotCase != 15)
    {
        FlagSet(FLAG_GOT_COIN_CASE);
        SetCoins(0);
        SetMoney(&gSaveBlock1Ptr->money, 10000);
    }
"""
    if args.ptbr:
        init += '\n    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);'
    setup = includes + 'extern volatile u32 gPilotCase;\n#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();',init)
    with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
