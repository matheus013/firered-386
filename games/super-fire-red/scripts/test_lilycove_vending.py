"""Check both Lilycove vending machines, prices, insufficient cash and cancellation."""
from pathlib import Path
from unittest.mock import patch
import argparse
import test_dewford_journey as driver
from test_hoenn_landmarks import SHOP
from test_victory_road import run_paths

VEND = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 520)
    {
        static const u16 drinks[] = {ITEM_FRESH_WATER, ITEM_SODA_POP, ITEM_LEMONADE};
        static const u16 costs[] = {200, 300, 350};
        u8 choice = (gPilotCase - 1) % 5;
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 145 && (choice == 1 || choice == 2)) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 165 && choice == 2) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 190) gPilotShot = 21;
        if (sCoastFrames == 205) gPilotKeys = choice == 3 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 300) gPilotShot = 22;
        if (sCoastFrames >= 315 && sCoastFrames % 16 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 520)
        {
            u16 expected = choice == 4 ? 199 : 1000;
            u8 i;
            if (choice < 3) expected -= costs[choice];
            if (!field || GetMoney(&gSaveBlock1Ptr->money) != expected)
                gPilotResult[7] = 2;
            for (i = 0; i < ARRAY_COUNT(drinks); i++)
                if (BagGetQuantityByItemId(drinks[i]) != (choice == i))
                    gPilotResult[7] = 3;
        }
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'vending'
    out.mkdir(exist_ok=True)
    room = SHOP+'ROOFTOP'
    paths = [[(room,x,2),('DOWN',room,x,3)] for x in (9,10) for _ in range(5)]
    anchor = '    if (arrived && field && surf == step->surfing)'
    keys = VEND.replace('choice = (gPilotCase - 1) % 5','choice = 3') if args.baseline else VEND
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK,anchor,keys+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    SetMoney(&gSaveBlock1Ptr->money, gPilotCase % 5 == 0 ? 199 : 1000);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths[:1] if args.baseline else paths)


if __name__ == '__main__':
    main()
