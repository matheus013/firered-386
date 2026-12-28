"""Enter the Violet classroom, Kurt's house and the Goldenrod florist via the street."""
import argparse
import json
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

VIOLET = 'MAP_JOHTO_VIOLET_CITY'
AZALEA = 'MAP_JOHTO_AZALEA_TOWN'
GOLDENROD = 'MAP_JOHTO_GOLDENROD_CITY'
DOORS = [(VIOLET,39,37),(AZALEA,19,12),(GOLDENROD,44,12)]


def path(outside, suffix, mat, commands):
    room = outside[0]+'_'+suffix
    x,y = mat,7
    steps = [outside, ('UP',room,x,y)]
    for key in commands:
        x += key == 'RIGHT'
        y -= key == 'UP'
        steps.append((key,room,x,y))
    for key in reversed(commands):
        x -= key == 'RIGHT'
        y += key == 'UP'
        steps.append(('LEFT' if key=='RIGHT' else 'DOWN',room,x,y))
    steps.append(('DOWN',*outside))
    return steps


QUIZ = """
    if ((gPilotCase == 1 || gPilotCase == 4) && sCoastIndex == sStops[gPilotCase-1] + 8 && sCoastFrames < 385)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 175 || sCoastFrames == 320)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sCoastFrames == 175 ? 31 : 32;
        }
        if (sCoastFrames == 185) gPilotKeys = gPilotCase == 1 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames >= 340 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


SHOP = """
    if (gPilotCase != 1 && gPilotCase != 4 && sCoastIndex == sStops[gPilotCase-1] + 5 && !gPilotResult[8])
    {
        static const u16 items[] = {SELECTED_ITEMS};
        static const u8 rows[] = {SELECTED_ROWS};
        u16 item = items[gPilotCase-1];
        u8 row = rows[gPilotCase-1];
        bool8 florist = item >= ITEM_CHERI_BERRY;
        u32 money = GetMoney(&gSaveBlock1Ptr->money);
        gPilotKeys = 0;
        if (++sCoastFrames > 1800)
        {
            gPilotResult[7] = 2;
            gPilotShot = 100;
            gPilotStage = 3;
            return;
        }
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 205) gPilotShot = 31;
        if (money == 10000)
        {
            if (sCoastFrames < 120 || sCoastFrames >= 300)
            {
                if (sCoastFrames % 20 == 0) gPilotKeys = A_BUTTON;
            }
            else if (sCoastFrames >= 215 && sCoastFrames < 215 + 14*row && (sCoastFrames - 215) % 14 == 0)
                gPilotKeys = DPAD_DOWN;
            if (sCoastFrames == 292) gPilotShot = 34;
            return;
        }
        if (!gPilotResult[9])
        {
            gPilotShot = 32;
            gPilotResult[9] = 1;
        }
        if (gMain.callback1 != CB1_Overworld || ArePlayerFieldControlsLocked()
            || ScriptContext_IsEnabled() || gPaletteFade.active)
        {
            if (sCoastFrames % 20 == 0) gPilotKeys = B_BUTTON;
            return;
        }
        if (money + ItemId_GetPrice(item) != 10000 || BagGetQuantityByItemId(item) != 1
            || (florist && !CheckBagHasItem(ITEM_BERRY_POUCH, 1)) || !CheckHeap())
        {
            gPilotShot = 100;
            gPilotResult[7] = 3;
            gPilotStage = 3;
            return;
        }
        gPilotResult[8] = 1;
        gPilotResult[10] = money;
        gPilotResult[11] = money >> 8;
        gPilotShot = 33;
        sCoastFrames = 0;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--ptbr',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled game copy with DEWFORD_ACTIVE unset')
    out = build/'services'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build,out,[[pos] for pos in DOORS],True)
        return
    paths = [path(DOORS[0], 'TRAINER_SCHOOL', 4, ['RIGHT']*2+['UP']*4),
             path(DOORS[1], 'KURTS_HOUSE', 4, ['UP']*3),
             path(DOORS[2], 'FLOWER_SHOP', 3, ['UP']*3)]
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\nextern bool32 CheckHeap(void);\n'+driver.HOOK
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    # Include every shop row in both modes. Preserve the first six case numbers.
    prices = {entry['itemId']:entry['price'] for entry in json.loads((driver.GAME/'src/data/items.json').read_bytes())['items']}
    stocks = [[]]
    for name in ('Johto_AzaleaTown_KurtsHouse','Johto_GoldenrodCity_FlowerShop'):
        script = (driver.GAME/'data/maps'/name/'scripts.inc').read_text(encoding='utf8')
        items = re.findall(r'\.2byte (ITEM_\w+)',script)
        assert items and items[-1] == 'ITEM_NONE'
        assert all(prices[item] > 0 for item in items[:-1])
        stocks.append(items[:-1])
    cases = [(i,0,hc) for hc in (0,1) for i in range(3)]
    cases.extend((i,row,hc) for row in range(1,max(map(len,stocks))) for hc in (0,1)
                 for i in (1,2) if row < len(stocks[i]))
    chosen = [stocks[i][row] if i else 'ITEM_NONE' for i,row,hc in cases]
    shop = SHOP.replace('SELECTED_ITEMS', ','.join(chosen)).replace('SELECTED_ROWS', ','.join(str(row) for i,row,hc in cases))
    hook = driver.replace_once(hook,anchor,shop+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook,anchor,QUIZ+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n'+driver.SETUP
    setup = driver.replace_once(setup,'    WarpIntoMap();','''
    WarpIntoMap();
    {
        static const u8 hardcore[] = {TEST_MODES};
        Nuzlocke_ChooseMode(hardcore[gPilotCase-1] ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    }
    SetMoney(&gSaveBlock1Ptr->money,10000);
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('TEST_MODES', ','.join(str(hc) for i,row,hc in cases))
    setup = setup.replace('LANGUAGE_TEST','GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,[paths[i] for i,row,hc in cases])
    assert (out/'sea-case1-step31.png').read_bytes() != (out/'sea-case4-step31.png').read_bytes()
    for case, raw in re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text()):
        if case not in ('1','4'):
            row = bytes.fromhex(raw)
            assert list(row[8:10]) == [1,1], case
            item = chosen[int(case)-1]
            assert int.from_bytes(row[10:12],'little') == 10000 - prices[item], (case,item)


if __name__ == '__main__':
    main()
