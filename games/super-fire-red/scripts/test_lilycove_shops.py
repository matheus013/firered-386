"""Walk from Lilycove to each clerk, buy, close the menu and return to the street."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_landmarks import SHOP, L
from test_hoenn_mart_purchase import PURCHASE
from test_victory_road import run_paths

COUNTERS = [
    (2, 7, 'POKE_BALL'), (2, 10, 'POTION'),
    (3, 8, 'PROTEIN'), (3, 10, 'X_SPEED'),
    (4, 7, 'TM38_FIRE_BLAST'), (4, 9, 'TM17_PROTECT'),
    (5, 7, 'ORANGE_MAIL'), (5, 9, 'GLITTER_MAIL'),
    (5, 15, 'HARBOR_MAIL'), (5, 17, 'RETRO_MAIL'),
]


def trip(floor, x):
    route = [(L, 27, 7), ('UP', SHOP+'1F', 8, 7)]

    def walk(keys):
        for key in keys:
            _, room, a, b = route[-1]
            direction, dx, dy = dict(U=('UP',0,-1),D=('DOWN',0,1),
                                     R=('RIGHT',1,0),L=('LEFT',-1,0))[key]
            route.append((direction,room,a+dx,b+dy))

    walk('UUU'+'R'*8+'UU')
    route.append(('UP',SHOP+'2F',16,2))
    walk('LLL')
    if floor >= 3:
        route.append(('UP',SHOP+'3F',13,2))
    if floor >= 4:
        walk('RRR')
        route.append(('UP',SHOP+'4F',16,2))
        walk('LLL')
    if floor == 5:
        route.append(('UP',SHOP+'5F',13,2))
    if x <= 12:
        walk('LDD'+'L'*(12-x))
    else:
        walk('DD'+'R'*(x-13))
    back = []
    for previous, current in zip(route,route[1:]):
        room, a, b = previous[-3:]
        key = dict(UP='DOWN',DOWN='UP',LEFT='RIGHT',RIGHT='LEFT')[current[0]]
        if current[1] != room and room != L:
            key = 'UP'
        back.append((key,room,a,b))
    return route+back[::-1], len(route)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--en', action='store_true')
    parser.add_argument('--stationery', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build/'purchases'
    out.mkdir(exist_ok=True)
    paths, cases = [], []
    for floor,x,item in COUNTERS:
        if args.stationery and floor != 5:
            continue
        path, stop = trip(floor,x)
        paths.append(path)
        cases.append('{%d, ITEM_%s, DPAD_%s}' % (stop,item,'UP' if floor==3 or (floor==5 and x<12) else 'DOWN'))
    probe = '''
    static const struct {u16 stop, item, face;} counters[] = {
        %s
    };
    u8 index = (gPilotCase - 1) %% ARRAY_COUNT(counters);
    ''' % ',\n        '.join(cases)
    purchase = PURCHASE.replace('+ 6 &&','+ counters[index].stop &&').replace(
        'ITEM_ULTRA_BALL','counters[index].item').replace('DPAD_LEFT','counters[index].face')
    purchase = purchase.replace('gPilotShot = 21;', 'gPilotShot = 81;').replace(
        'gPilotShot = 22;', 'gPilotShot = 82;').replace('gPilotShot = 23;', 'gPilotShot = 83;')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\nextern bool32 CheckHeap(void);\n'
    hook += driver.replace_once(driver.HOOK,anchor,'    {\n'+probe+purchase+'    }\n'+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\nextern volatile u32 gPilotCase;\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase > NUM_COUNTERS ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('NUM_COUNTERS',str(len(cases)))
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths*2)
    for i in range(1,2*len(cases)+1):
        assert (out/f'sea-case{i}-step82.png').is_file(), i


if __name__ == '__main__':
    main()
