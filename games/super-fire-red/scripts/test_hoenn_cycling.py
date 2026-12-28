"""Use both Route 110 gatehouses and Lilycove entrances; test bicycle, shops and guides."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_mart_purchase import PURCHASE
from test_rustboro_interiors import Walk
from test_victory_road import run_paths


def room(outside,x,y,key,mat,enter,exit,shop=False):
    city = 'MAP_HOENN_'+outside
    w = Walk(x,y,city+'_'+key,mat,city)
    w.go(enter)
    w.stop = len(w.path)
    if not shop:
        w.inspect()
    w.go(exit)
    w.leave()
    return w


def cycle(north):
    street = 'MAP_HOENN_ROUTE110'
    gate = street+'_SEASIDE_CYCLING_ROAD_'+('NORTH' if north else 'SOUTH')+'_ENTRANCE'
    x,y = (15,17) if north else (16,89)
    w = Walk(x,y,gate,(1,5),street)
    w.go('U1 R6')
    w.inspect()
    w.go('R6 D1')
    w.path += [('DOWN',street,x+3,y),('UP',gate,12,5)]
    w.go('U1 L10 D1')
    w.leave()
    return w


def contest():
    city = 'MAP_HOENN_LILYCOVE_CITY'
    lobby,hall = city+'_CONTEST_LOBBY',city+'_CONTEST_HALL'
    w = Walk(23,25,lobby,(14,11),city)
    w.go('U7')
    w.inspect()
    w.go('L5 U2')
    w.path.append(('UP',hall,19,32))
    w.go('U2 R6')
    w.inspect()
    w.go('R6 D2')
    w.path.append(('DOWN',lobby,21,2))
    w.path.append(('UP',hall,30,32))
    w.go('U1 L10 D1')
    w.path.append(('DOWN',lobby,9,2))
    w.go('D2 R6 D7')
    w.leave()
    return w


TALK = """
    if (sTalk[sCoastIndex] && sCoastFrames <= 540)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 145)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sTalk[sCoastIndex];
        }
        if (sCoastFrames == 275 && gPilotCase == 9)
            gPilotShot = 130;
        if (sCoastFrames >= 160 && sCoastFrames % 18 == 0 && !field)
            gPilotKeys = A_BUTTON;
        return;
    }
    if (sCoastIndex == sStops[gPilotCase]-1)
    {
        if (gPilotCase == 5 && gPlayerParty[0].hp != 1) gPilotResult[7] = 5;
        if (gPilotCase == 1 || gPilotCase >= 9)
        {
            bool8 bike = gPilotCase == 9 || gPilotCase == 10 || gPilotCase == 13;
            if (BagGetQuantityByItemId(ITEM_BICYCLE) != bike || FlagGet(FLAG_GOT_BICYCLE) != (gPilotCase == 9 || gPilotCase == 10)
                || BagGetQuantityByItemId(ITEM_BIKE_VOUCHER) != (gPilotCase >= 12)) gPilotResult[7] = 6;
        }
    }
"""

SETUP = """
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase == 5 || gPilotCase == 7 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    if (gPilotCase == 9 || gPilotCase == 11) FlagSet(FLAG_GOT_BIKE_VOUCHER);
    if (gPilotCase == 9) AddBagItem(ITEM_BIKE_VOUCHER, 1);
    if (gPilotCase >= 12)
    {
        u16 i;
        FlagSet(FLAG_GOT_BIKE_VOUCHER);
        AddBagItem(ITEM_BIKE_VOUCHER, 1);
        if (gPilotCase == 13)
            AddBagItem(ITEM_BICYCLE, 1);
        else
            for (i = 1; i < ITEMS_COUNT; i++)
                if (i != ITEM_BICYCLE && i != ITEM_BIKE_VOUCHER && ItemId_GetPocket(i) == POCKET_KEY_ITEMS)
                    AddBagItem(i, 1);
    }
    if (gPilotCase == 10)
    {
        FlagSet(FLAG_GOT_BICYCLE);
        AddBagItem(ITEM_BICYCLE, 1);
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
    out = build/'cycling'
    out.mkdir(exist_ok=True)
    walks = [room('MAUVILLE_CITY',35,6,'BIKE_SHOP',(3,8),'U2 L1','R2 D2'),
             cycle(True),cycle(False),
             room('ROUTE109',12,6,'SEASHORE_HOUSE',(6,9),'U6','D4 R1 D2',True),
             room('ROUTE111',26,19,'OLD_LADYS_REST_STOP',(3,7),'U2 R3 U1','D1 L2 D2'),
             room('ROUTE111',13,114,'WINSTRATE_FAMILYS_HOUSE',(3,7),'U1 R4','L3 D1'),
             room('ROUTE113',33,6,'GLASS_WORKSHOP',(3,8),'U4 L1','R2 D4',True),
             contest()]
    if args.baseline:
        run_paths(build,out,[[w.start] for w in walks],True)
        return
    walks += [walks[0]]*5
    paths,visits = [],[]
    for w in walks:
        paths.append(w.path)
        start = len(visits)
        visits.extend(['0']*len(w.path))
        for i,(step,_) in enumerate(w.actions):
            visits[start+step] = str(121+i)
    decl = ('#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
            'extern bool32 CheckHeap(void);\nstatic const u8 sTalk[] = {'+','.join(visits)+'};\n')
    store = f'((gPilotCase == 4 && sCoastIndex == sStops[3]+{walks[3].stop}) || (gPilotCase == 7 && sCoastIndex == sStops[6]+{walks[6].stop}))'
    buy = driver.replace_once(PURCHASE,'sCoastIndex == sStops[gPilotCase - 1] + 6',store)
    buy = buy.replace('DPAD_LEFT','DPAD_UP').replace('ITEM_ULTRA_BALL','(gPilotCase == 4 ? ITEM_FRESH_WATER : ITEM_BLUE_FLUTE)')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = decl+driver.replace_once(driver.HOOK,anchor,buy+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook,anchor,TALK+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n#include "item.h"\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();',SETUP)
    setup = setup.replace('    CalculatePlayerPartyCount();','    CalculatePlayerPartyCount();\n    gPlayerParty[0].hp = 1;',1)
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
