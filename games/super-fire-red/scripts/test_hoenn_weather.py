"""Walk Route 119 interiors, check both advice branches and purchase all weather TMs."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_mart_purchase import PURCHASE
from test_rustboro_interiors import TALK, Walk
from test_victory_road import run_paths
from test_coastal_services import PROBE

ROUTE = 'MAP_HOENN_ROUTE119'
ORDERS = ('TM18','TM11','TM07','TM37')


def lab():
    base = ROUTE+'_WEATHER_INSTITUTE_'
    w = Walk(6,33,base+'1F',(9,12),ROUTE)
    w.go('U2 L4 U5')
    w.inspect()
    w.go('D2 R9 U4 R3 U1')
    w.stairs(base+'2F')
    w.go('L1 D3')
    stop = len(w.path)
    w.go('U3 R1')
    w.stairs(base+'1F')
    w.go('D1 L3 D4 L9 D3 R5 D2')
    w.leave()
    return w,stop


def house():
    w = Walk(33,110,ROUTE+'_HOUSE',(3,8),ROUTE)
    w.go('U2 R4 U3')
    w.inspect()
    w.go('D3 L3 D2')
    w.leave()
    return w


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--en',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable game copy with DEWFORD_ACTIVE unset')
    out = build/'weather'
    out.mkdir(exist_ok=True)
    store,stop = lab()
    if args.baseline:
        run_paths(build,out,[[w.start] for w in (store,house())],True)
        return
    paths,visits = [],[]
    for w in [store]*len(ORDERS)+[house()]:
        paths.append(w.path)
        start = len(visits)
        visits.extend(['{0,0}']*len(w.path))
        for i,(step,answer) in enumerate(w.actions):
            visits[start+step] = f'{{{121+i},{answer}}}'
    decl = ('#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n'
            'extern bool32 CheckHeap(void);\nextern u16 HerbCursor(void);\n'
            'static const struct {u8 shot,answer;} sVisit[] = {'+','.join(visits)+'};\n'
            'static const u16 sWeatherTMs[] = {'+','.join('ITEM_'+i for i in ORDERS)+'};\n')
    buy = PURCHASE.replace('if (sCoastIndex ==','if (gPilotCase <= ARRAY_COUNT(sWeatherTMs) && sCoastIndex ==')
    buy = buy.replace('+ 6 &&',f'+ {stop} &&').replace('DPAD_LEFT','DPAD_DOWN')
    buy = buy.replace('ITEM_ULTRA_BALL','sWeatherTMs[gPilotCase-1]')
    buy = buy.replace('                gPilotKeys = A_BUTTON;', '''            {
                u16 pos = HerbCursor();
                u8 target = gPilotCase - 1;
                if (pos == target) gPilotShot = 24;
                gPilotKeys = pos < target ? DPAD_DOWN : A_BUTTON;
            }''')
    # Keep shop captures distinct from step numbers in this long walk.
    for shot in range(21,25):
        buy = buy.replace(f'gPilotShot = {shot};',f'gPilotShot = {120+shot};')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = decl+driver.replace_once(driver.HOOK,anchor,buy+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook,anchor,TALK+anchor)
    setup = 'extern volatile u32 gPilotCase;\n#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase == 2 || gPilotCase == 4 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('u16 move = MOVE_SURF;', 'u16 move = gPilotCase == 2 ? MOVE_TACKLE : MOVE_SURF;')
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    p = build/'src/shop.c'
    original = p.read_bytes()
    for old in out.glob('sea-case*-step14[0-3].png'):
        old.unlink()
    try:
        p.write_bytes(original+PROBE.encode())
        with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
            run_paths(build,out,paths)
    finally:
        p.write_bytes(original)
    for i in range(1,len(ORDERS)+1):
        assert (out/f'sea-case{i}-step142.png').is_file(), i
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
