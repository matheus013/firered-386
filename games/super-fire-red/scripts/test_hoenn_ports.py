"""Walk into each port, board both ways, cancel, test the League gate and visit the motel."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_rustboro_interiors import Walk
from test_victory_road import run_paths

SLATE, LILY = 'MAP_HOENN_SLATEPORT_CITY', 'MAP_HOENN_LILYCOVE_CITY'
PIERS = {SLATE:(28,13), LILY:(12,33)}


def ferry(city, board=False):
    w = Walk(*PIERS[city], city+'_HARBOR', (11,14), city)
    w.go('U2 L3 U1')
    if not board:
        w.inspect()
        w.go('D1 R4 D2')
        w.leave()
        return w
    # Only the first step of a case sets the player position. The ship must
    # deliver the player to the next specified landing via the actual script.
    for dest in (LILY, SLATE):
        w.actions.append((len(w.path),1))
        w.path.append(('UP',dest+'_HARBOR',8,11))
        w.go('D1 R3 D2')
        w.path.append(('DOWN',dest,*PIERS[dest]))
        if dest == LILY:
            w.path.append(('UP',dest+'_HARBOR',11,14))
            w.go('U2 L3 U1')
    return w


def motel():
    base = LILY+'_COVE_LILY_MOTEL_'
    w = Walk(37,25,base+'1F',(5,8),LILY)
    w.go('U2 R5 U2')
    w.inspect()
    w.go('D2 L5 U4 L3')
    w.stairs(base+'2F')
    w.go('R3 D2')
    w.inspect('LEFT')
    w.go('U2 L3')
    w.stairs(base+'1F')
    w.go('R4 D6')
    w.leave()
    return w


INPUT = """
    if (gPilotCase == 7 && gPlayerParty[0].hp != 1) gPilotResult[7] = 6;
    if (sVisit[sCoastIndex].shot)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 150)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sVisit[sCoastIndex].shot;
        }
        if (sCoastFrames >= 180 && !field && sCoastFrames % 18 == 0)
            gPilotKeys = (sVisit[sCoastIndex].board || gPilotCase >= 5) ? A_BUTTON : B_BUTTON;
        if (sCoastFrames < 200 || !arrived || !field) return;
    }
"""

PROBE = """
    if (task->data[1] == 49)
    {
        extern volatile u32 gPilotShot;
        gPilotShot = GetDirectionOfTravel() == DIRN_EASTBOUND ? 181 : 182;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--en',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable game copy with DEWFORD_ACTIVE unset')
    out = build/'ports'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build,out,[[w.start] for w in (ferry(SLATE),ferry(LILY),motel())],True)
        return
    paths,visits = [],[]
    for w in [ferry(SLATE,True)]*2+[ferry(SLATE),ferry(LILY)]*2+[motel()]:
        paths.append(w.path)
        start = len(visits)
        visits.extend(['{0,0}']*len(w.path))
        for i,(step,answer) in enumerate(w.actions):
            visits[start+step] = f'{{{121+i},{answer}}}'
    decl = ('static const struct {u8 shot,board;} sVisit[] = {'+','.join(visits)+'};\n')
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = decl+driver.replace_once(driver.HOOK,anchor,INPUT+anchor)
    setup = '#include "game_settings.h"\n#include "nuzlocke.h"\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase == 2 || gPilotCase == 7 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    if (gPilotCase <= 4) FlagSet(FLAG_SYS_GAME_CLEAR);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('    CalculatePlayerPartyCount();','    CalculatePlayerPartyCount();\n    gPlayerParty[0].hp = 1;',1)
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    p = build/'src/seagallop.c'
    original = p.read_bytes()
    anchor = '    if (++task->data[1] == 140)'
    for old in out.glob('sea-case*-step18[01].png'):
        old.unlink()
    try:
        p.write_text(driver.replace_once(original.decode(),anchor,PROBE+anchor))
        with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
            run_paths(build,out,paths)
    finally:
        p.write_bytes(original)
    for case in range(1,8):
        for direction in (180,181):
            assert (out/f'sea-case{case}-step{direction}.png').exists() == (case <= 2)
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
