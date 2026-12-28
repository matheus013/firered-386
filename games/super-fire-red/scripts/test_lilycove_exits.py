"""Check Lilycove shop refusal, cancellation and repeated purchase flows on mGBA."""
from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_lilycove_shops import trip
from test_victory_road import run_paths

# The probe observes the real callbacks. Inputs still go through the joypad.
OBSERVE = """
u8 PilotShopMenu(void)
{
    if (gPaletteFade.active)
        return 0;
    if (FuncIsActiveTask(Task_ShopMenu))
        return 1;
    if (FuncIsActiveTask(Task_BuyMenu))
        return 2;
    if (FuncIsActiveTask(Task_BuyHowManyDialogueHandleInput))
        return 3;
    if (FuncIsActiveTask(Task_ReturnToItemListAfterItemPurchase))
        return 4;
    return 0;
}
"""

SETUP = """
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase > 5 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, (gPilotCase-1)%5 == 0 ? 0 : 10000);
    if ((gPilotCase-1)%5 == 1)
    {
        u16 item;
        for (item = ITEM_ANTIDOTE; item < ITEM_TM01 && CheckBagHasSpace(ITEM_POTION, 1); ++item)
            if (ItemId_GetPocket(item) == POCKET_ITEMS)
                AddBagItem(item, 1);
    }
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""

PRESS = """
    if (sCoastIndex == sStops[gPilotCase - 1] + COUNTER && !gPilotResult[8])
    {
        u8 scenario = (gPilotCase - 1) % 5;
        u16 count = BagGetQuantityByItemId(ITEM_POTION);
        u32 money = GetMoney(&gSaveBlock1Ptr->money);
        u8 menu = PilotShopMenu();
        u8 *exit = &gPilotResult[9];
        gPilotKeys = 0;
        if (++sCoastFrames > 2200)
        {
            gPilotResult[7] = 2;
            gPilotShot = 100;
            gPilotStage = 3;
            return;
        }
        if (sCoastFrames == 1)
            gPilotKeys = DPAD_DOWN;
        if (sCoastFrames % 20)
            return;
        if (!*exit)
        {
            if ((scenario < 2 && gPilotResult[20] == scenario + 1)
                || (scenario == 2 && menu == 2)
                || (scenario == 3 && menu == 3)
                || (scenario == 4 && money == 10000 - 2 * ItemId_GetPrice(ITEM_POTION)))
            {
                gPilotShot = 81;
                *exit = 1;
            }
            else if (scenario == 4 && money < 10000 && !gPilotResult[21])
            {
                // Back out to "Anything else?" after payment, then buy again.
                if (menu == 1)
                {
                    gPilotResult[21] = 1;
                    gPilotShot = 82;
                    gPilotKeys = A_BUTTON;
                }
                else if (menu == 2)
                    gPilotKeys = B_BUTTON;
                else if (menu == 4)
                    gPilotKeys = A_BUTTON;
                return;
            }
            else
            {
                gPilotKeys = A_BUTTON;
                return;
            }
        }
        if (gMain.callback1 != CB1_Overworld || ArePlayerFieldControlsLocked()
            || ScriptContext_IsEnabled() || gPaletteFade.active)
        {
            gPilotKeys = B_BUTTON;
            return;
        }
        if (money != (scenario == 0 ? 0 : 10000 - count * ItemId_GetPrice(ITEM_POTION))
            || count != (scenario == 4 ? 2 : 0) || !CheckHeap()
            || (scenario == 4 && !gPilotResult[21]))
            gPilotResult[7] = 3;
        gPilotResult[8] = 1;
        gPilotShot = 83;
        sCoastFrames = 0;
        return;
    }
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--en', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build/'shop-exits'
    out.mkdir(exist_ok=True)
    path, stop = trip(2, 10)
    includes = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n'
    hook = includes + 'extern bool32 CheckHeap(void);\nextern u8 PilotShopMenu(void);\n'
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook += driver.replace_once(driver.HOOK, anchor, PRESS.replace('COUNTER',str(stop))+anchor)
    setup = includes + '#include "game_settings.h"\n#include "nuzlocke.h"\nextern volatile u32 gPilotCase;\n'
    setup += driver.replace_once(driver.SETUP, '    WarpIntoMap();', SETUP)
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    shop = build/'src/shop.c'
    original = shop.read_bytes()
    source = 'extern unsigned char gPilotResult[];\n' + original.decode()
    for code, msg in enumerate(('YouDontHaveMoney','NoMoreRoomForThis'),1):
        anchor = f'BuyMenuDisplayMessage(taskId, gText_{msg}, BuyMenuReturnToItemList);'
        source = driver.replace_once(source,anchor,f'gPilotResult[20] = {code};\n        '+anchor)
    try:
        shop.write_text(source+OBSERVE)
        with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
            run_paths(build,out,[path]*10)
    finally:
        shop.write_bytes(original)
    for i in (5,10):
        assert (out/f'sea-case{i}-step81.png').is_file()


if __name__ == '__main__':
    main()
