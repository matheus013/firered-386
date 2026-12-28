"""Use Down at quantity 1 in Lilycove to test the maximum affordable order."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_lilycove_shops import trip
from test_victory_road import run_paths

# The shop menu is observed only; all choices are made through GBA inputs.
PROBE = """
u16 PilotStock(void)
{
    if (!gPaletteFade.active && FuncIsActiveTask(Task_BuyMenu))
        return GetShopItemId(sShopData.scrollOffset + sShopData.selectedRow);
    return ITEM_NONE;
}
s16 PilotCount(void)
{
    u8 id = FindTaskIdByFunc(Task_BuyHowManyDialogueHandleInput);
    return id == TASK_NONE ? -1 : gTasks[id].tItemCount;
}
"""
DECL = """
#include "money.h"
#include "item.h"
#include "constants/items.h"
extern bool32 CheckHeap(void);
extern u16 PilotStock(void);
extern s16 PilotCount(void);
"""
INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + STOP && !gPilotResult[8])
    {
        u32 start = sFunds[gPilotCase-1];
        u32 money = GetMoney(&gSaveBlock1Ptr->money);
        u16 item = gPilotCase == ARRAY_COUNT(sFunds) ? ITEM_TM38 : ITEM_RARE_CANDY;
        u16 price = ItemId_GetPrice(item);
        u32 expected = start / price;
        u16 selected = PilotStock();
        s16 amount = PilotCount();
        if (expected > 99) expected = 99;
        if (BASELINE) expected = 0;
        gPilotKeys = 0;
        if (++sCoastFrames > 1800)
        {
            gPilotShot = 100;
            gPilotResult[7] = 2;
            gPilotStage = 3;
            return;
        }
        if (sCoastFrames == 1) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames % 20) return;
        if (money == start && !(BASELINE && gPilotResult[10]))
        {
            if (amount >= 0)
            {
                if (!gPilotResult[9])
                {
                    gPilotKeys = DPAD_DOWN;
                    gPilotResult[9] = 1;
                    return;
                }
                gPilotShot = 121;
                gPilotResult[10] = 1;
                if (amount != expected) gPilotResult[7] = 3;
                gPilotKeys = BASELINE ? B_BUTTON : A_BUTTON;
                return;
            }
            gPilotKeys = selected && selected != item ? DPAD_DOWN : A_BUTTON;
            return;
        }
        if (gMain.callback1 != CB1_Overworld || ArePlayerFieldControlsLocked()
            || ScriptContext_IsEnabled() || gPaletteFade.active)
        {
            gPilotKeys = B_BUTTON;
            return;
        }
        if (!gPilotResult[10] || money + price * expected != start
            || BagGetQuantityByItemId(item) != expected || !CheckHeap())
            gPilotResult[7] = 4;
        gPilotResult[8] = 1;
        gPilotShot = 122;
        sCoastFrames = 0;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true',help='Expect zero at 65536 in a pre-fix build and cancel')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'qty'
    out.mkdir(exist_ok=True)
    path,stop = trip(4,7)
    funds = [65536,65537,131072,999999,15,65536]
    table = 'static const u32 sFunds[] = {'+','.join(map(str,funds))+'};\n'
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    control = INPUT.replace('STOP',str(stop)).replace('BASELINE',str(int(args.baseline)))
    hook = DECL+table+driver.replace_once(driver.HOOK,anchor,control+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n'+table
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase == ARRAY_COUNT(sFunds) ? GAME_MODE_NORMAL : GAME_MODE_HARDCORE);
    SetMoney(&gSaveBlock1Ptr->money, sFunds[gPilotCase-1]);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    shop = build/'src/shop.c'
    original = shop.read_bytes()
    try:
        shop.write_bytes(original+PROBE.encode())
        with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
            run_paths(build,out,[path]*(1 if args.baseline else len(funds)))
    finally:
        shop.write_bytes(original)


if __name__ == '__main__':
    main()
