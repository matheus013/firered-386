"""Enter Goldenrod bike shop, Bill’s house and Olivine café via the street."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

from test_johto_services import SHOP

GOLDENROD = 'MAP_JOHTO_GOLDENROD_CITY'
DOORS = [(GOLDENROD,44,39),(GOLDENROD,14,34),('MAP_JOHTO_OLIVINE_CITY',8,44)]


def path(outside, suffix, mat, commands):
    room = outside[0]+'_'+suffix
    x,y = mat
    steps = [outside, ('UP',room,x,y)]
    for key in commands:
        x += (key == 'RIGHT') - (key == 'LEFT')
        y -= key == 'UP'
        steps.append((key,room,x,y))
    for key in reversed(commands):
        x -= (key == 'RIGHT') - (key == 'LEFT')
        y += key == 'UP'
        steps.append(({'RIGHT':'LEFT','LEFT':'RIGHT','UP':'DOWN'}[key],room,x,y))
    steps.append(('DOWN',*outside))
    return steps


VISIT = """
    if ((gPilotCase <= 2 || (gPilotCase >= 4 && gPilotCase <= 7) || gPilotCase >= 13)
        && sCoastIndex == sStops[gPilotCase-1] + (gPilotCase >= 13 ? 8 : (gPilotCase == 2 || gPilotCase == 7) ? 5 : 4)
        && sCoastFrames < 700)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 150)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 31;
        }
        if (sCoastFrames == 180 && gPilotCase < 13) gPilotKeys = gPilotCase == 6 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 275)
        {
            if (JohtoPcActive() != (gPilotCase == 2 || gPilotCase == 13)) gPilotResult[7] = 5;
            gPilotShot = 32;
        }
        if (sCoastFrames >= 300 && sCoastFrames % 18 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 690)
        {
            bool8 bike = gPilotCase == 1 || gPilotCase == 5;
            if (!field || !CheckHeap() || BagGetQuantityByItemId(ITEM_BICYCLE) != bike
                || FlagGet(FLAG_GOT_BICYCLE) != bike
                || BagGetQuantityByItemId(ITEM_BIKE_VOUCHER) != (gPilotCase == 6))
                gPilotResult[7] = 6;
        }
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
    paths = [path(DOORS[0], 'BIKE_SHOP', (5,8), ['UP']*2),
             path(DOORS[1], 'BILLS_HOUSE', (7,9), ['UP']*3),
             path(DOORS[2], 'CAFE', (6,9), ['UP']*3 + ['RIGHT']*3),
             path(DOORS[1], 'BILLS_HOUSE', (7,9), ['LEFT']*3 + ['UP']*3)]
    includes = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook = includes + 'extern bool32 CheckHeap(void);\nextern bool8 JohtoPcActive(void);\n'+driver.HOOK
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    # Exchange, online PC, water, missing voucher, owned, refusal, offline PC.
    cases = [(i,0,0) for i in (0,1,2,0,0,0,1)]
    cases.extend((2,row,hc) for hc in (0,1) for row in range(3) if row or hc)
    cases.extend([(3,0,0), (3,0,1)])  # Walk to the terminal, online and offline.
    prices = dict(ITEM_FRESH_WATER=200, ITEM_SODA_POP=300, ITEM_LEMONADE=350)
    chosen = [list(prices)[row] if i == 2 else 'ITEM_NONE' for i,row,hc in cases]
    shop = driver.replace_once(SHOP, 'gPilotCase != 1 && gPilotCase != 4', '(gPilotCase == 3 || (gPilotCase >= 8 && gPilotCase <= 12))')
    shop = driver.replace_once(shop, 'sStops[gPilotCase-1] + 5','sStops[gPilotCase-1] + 8')
    shop = shop.replace('SELECTED_ITEMS', ','.join(chosen)).replace('SELECTED_ROWS', ','.join(str(row) for i,row,hc in cases))
    hook = driver.replace_once(hook,anchor,shop+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook,anchor,VISIT+anchor)
    setup = includes + '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n'+driver.SETUP
    setup = driver.replace_once(setup,'    WarpIntoMap();','''
    WarpIntoMap();
    {
        static const u8 hardcore[] = {TEST_MODES};
        Nuzlocke_ChooseMode(hardcore[gPilotCase-1] ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    }
    if (gPilotCase == 1 || gPilotCase == 6)
    {
        AddBagItem(ITEM_BIKE_VOUCHER,1);
        FlagSet(FLAG_GOT_BIKE_VOUCHER);
    }
    if (gPilotCase == 5)
    {
        AddBagItem(ITEM_BICYCLE,1);
        FlagSet(FLAG_GOT_BICYCLE);
    }
    if (gPilotCase == 7 || gPilotCase == 14) FlagSet(FLAG_SYS_PC_STORAGE_DISABLED);
    SetMoney(&gSaveBlock1Ptr->money,10000);
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('TEST_MODES', ','.join(str(hc) for i,row,hc in cases))
    setup = setup.replace('LANGUAGE_TEST','GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    pc = build/'src/pokemon_storage_system_menu.c'
    original = pc.read_bytes()
    try:
        pc.write_bytes(original+b'\nbool8 JohtoPcActive(void) { return FuncIsActiveTask(Task_PCMainMenu); }\n')
        with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
            run_paths(build,out,[paths[i] for i,row,hc in cases])
    finally:
        pc.write_bytes(original)
    for case, raw in re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text()):
        assert bytes.fromhex(raw)[7] == 0, (case, raw)
        if chosen[int(case)-1] != 'ITEM_NONE':
            row = bytes.fromhex(raw)
            assert list(row[8:10]) == [1,1], case
            item = chosen[int(case)-1]
            assert int.from_bytes(row[10:12],'little') == 10000 - prices[item], (case,item)


if __name__ == '__main__':
    main()
