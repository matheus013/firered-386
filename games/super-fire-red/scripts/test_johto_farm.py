"""Check both barn doors, the herd interaction and a milk purchase on Route 39."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_mart_purchase import PURCHASE
from test_victory_road import run_paths

ROAD = 'MAP_JOHTO_ROUTE39'
BARN = ROAD + '_BARN'
HOUSE = ROAD + '_FARM_HOUSE'


def paths():
    house = [(ROAD, 21, 16), *(('UP', HOUSE, 4, y) for y in range(8, 4, -1)),
             *(('DOWN', HOUSE, 4, y) for y in range(6, 9)), ('DOWN', ROAD, 21, 16)]
    barn = [(ROAD, 15, 16), *(('UP', BARN, 8, y) for y in range(18, 12, -1)),
            *(('DOWN', BARN, 8, y) for y in range(14, 19)), ('DOWN', ROAD, 15, 16)]
    east = [(ROAD, 16, 16), ('UP', BARN, 9, 18), ('UP', BARN, 9, 17),
            ('DOWN', BARN, 9, 18), ('DOWN', ROAD, 16, 16)]
    return [house, barn, east]


HERD = """
    if (gPilotCase == 2 && sCoastIndex == sStops[1] + 7 && sCoastFrames < 290)
    {
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 41;
        }
        if (sCoastFrames >= 200 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/('farm-ptbr' if args.ptbr else 'farm')
    out.mkdir(exist_ok=True)
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\nextern bool32 CheckHeap(void);\n' + driver.HOOK
    shop = PURCHASE.replace('ITEM_ULTRA_BALL', 'ITEM_MOOMOO_MILK').replace('DPAD_LEFT','DPAD_UP')
    shop = shop.replace('sCoastIndex == sStops[gPilotCase - 1] + 6', 'gPilotCase == 1 && sCoastIndex == 5')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = driver.replace_once(hook, anchor, shop + anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, HERD + anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', """    WarpIntoMap();
    GameSettings_SetLanguage(LANGUAGE_TEST);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;""")
    setup = setup.replace("LANGUAGE_TEST", "GAME_LANGUAGE_PTBR" if args.ptbr else "GAME_LANGUAGE_EN")
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths())
    raw = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    row = bytes.fromhex(raw[1])
    assert row[8:10] == bytes([1,1]) and int.from_bytes(row[10:12], 'little') == 9500
    print('PASS milk purchase, herd and both barn entrances')


if __name__ == '__main__':
    main()
