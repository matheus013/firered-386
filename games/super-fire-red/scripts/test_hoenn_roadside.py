"""Walk all seven Hoenn roadside interiors, verify purchases, storage, and stone trades."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_mart_purchase import PURCHASE
from test_rustboro_interiors import TALK, Walk
from test_victory_road import run_paths

ROOMS = (
    (104,17,51,'MR_BRINEYS_HOUSE',5,8,'U4','D2 R1 D2'),
    (104,5,19,'PRETTY_PETAL_FLOWER_SHOP',2,8,'U4 R5','L4 D4'),
    (114,29,6,'FOSSIL_MANIACS_HOUSE',4,7,'U4','D3 R1 D1'),
    (114,27,37,'LANETTES_HOUSE',5,7,'U2','D1 R1 D1'),
    (116,38,9,'TUNNELERS_REST_HOUSE',4,8,'U2 R2','L1 D2'),
    (123,22,7,'BERRY_MASTERS_HOUSE',3,7,'U1 R1 U1','D2'),
    (124,70,49,'DIVING_TREASURE_HUNTERS_HOUSE',3,8,'U2 R2 U1','D1 L1 D2'),
)


def visit(i,answer=0):
    route,x,y,key,mat_x,mat_y,enter,leave = ROOMS[i]
    outside = f'MAP_HOENN_ROUTE{route}'
    w = Walk(x,y,outside+'_'+key,(mat_x,mat_y),outside)
    w.go(enter)
    w.stop = len(w.path)
    if i not in (1,5):
        w.inspect(answer=answer)
    w.go(leave)
    w.leave()
    return w


TRADES = """
    if (((gPilotCase >= 7 && gPilotCase <= 13) || gPilotCase == 15) && sCoastIndex == sStops[gPilotCase]-1)
    {
        static const u16 stones[] = {ITEM_FIRE_STONE,ITEM_WATER_STONE,ITEM_THUNDER_STONE,ITEM_LEAF_STONE};
        u8 i;
        for (i = 0; i < 4; i++)
        {
            if (BagGetQuantityByItemId(ITEM_RED_SHARD+i) != (i == 0 && (gPilotCase == 12 || gPilotCase == 13 || gPilotCase == 15))
                || BagGetQuantityByItemId(stones[i]) != (gPilotCase == 7+i || (i == 1 && gPilotCase == 15)))
                gPilotResult[7] = 6;
        }
    }
"""

SETUP = """
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase == 6 || gPilotCase == 10 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    if (gPilotCase >= 7 && gPilotCase <= 10)
        AddBagItem(ITEM_RED_SHARD + gPilotCase - 7, 1);
    if (gPilotCase == 12 || gPilotCase == 13 || gPilotCase == 15)
        AddBagItem(ITEM_RED_SHARD, 1);
    if (gPilotCase == 15) AddBagItem(ITEM_BLUE_SHARD, 1);
    if (gPilotCase == 13)
    {
        u16 item;
        for (item = ITEM_POTION; item <= ITEM_SHOAL_SHELL; item++)
            AddBagItem(item, 1);
        for (item = ITEM_HP_UP; item <= ITEM_CALCIUM; item++)
            AddBagItem(item, 1);
        AddBagItem(ITEM_ZINC, 1);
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
    out = build/'roadside'
    out.mkdir(exist_ok=True)
    walks = [visit(i,int(i in (3,6))) for i in range(len(ROOMS))]
    if args.baseline:
        run_paths(build,out,[[w.start] for w in walks],True)
        return
    # Blue, yellow, green, no shards, cancel, full bag, decline Lanette.
    walks += [visit(6,1)]*3+[visit(6),visit(6),visit(6,1),visit(3),visit(6,2)]
    paths,visits = [],[]
    for w in walks:
        paths.append(w.path)
        start = len(visits)
        visits.extend(['{0,0}']*len(w.path))
        for step,answer in w.actions:
            visits[start+step] = f'{{121,{answer}}}'
    decl = ('#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n'
            'extern bool32 CheckHeap(void);\n'
            'static const struct {u8 shot,answer;} sVisit[] = {'+','.join(visits)+'};\n')
    store = f'((gPilotCase == 2 && sCoastIndex == sStops[1]+{walks[1].stop}) || (gPilotCase == 6 && sCoastIndex == sStops[5]+{walks[5].stop}))'
    buy = driver.replace_once(PURCHASE,'sCoastIndex == sStops[gPilotCase - 1] + 6',store)
    buy = buy.replace('DPAD_LEFT','DPAD_UP').replace('ITEM_ULTRA_BALL','(gPilotCase == 2 ? ITEM_CHERI_BERRY : ITEM_ORAN_BERRY)')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = decl+driver.replace_once(driver.HOOK,anchor,buy+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    # Last case declines red, accepts blue and checks that red was retained.
    talk = TALK.replace('if (sCoastFrames >= 285', "if (gPilotCase == 15 && sCoastFrames == 275) gPilotKeys = A_BUTTON;\n        if (sCoastFrames >= 285")
    hook = driver.replace_once(hook,anchor,talk+TRADES+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n#include "item.h"\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();',SETUP)
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
