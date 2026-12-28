"""Check both bike shops against real inventory and flags; baseline reproduces Cerulean's full-bag loss."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_rustboro_interiors import Walk
from test_victory_road import run_paths

# Fixture columns: fill pocket, voucher, voucher flag, bike, bike flag.
CASES = (
    (1,1,1,0,0),  # No space: keep the voucher.
    (0,1,1,0,0),  # Ordinary exchange.
    (0,0,0,0,0),  # No voucher: leave without purchasing.
    (0,0,1,0,0),  # A stale voucher flag is not a second voucher.
    (0,1,1,1,0),  # Existing bicycle but no ownership flag.
    (0,0,1,1,1),  # Already redeemed.
    (0,1,0,0,0),  # Quest not unlocked.
)


def visit(mauville):
    if mauville:
        w = Walk(35,6,'MAP_HOENN_MAUVILLE_CITY_BIKE_SHOP',(3,8),'MAP_HOENN_MAUVILLE_CITY')
        w.go('U2 L1')
        w.inspect()
        w.go('R2 D2')
    else:
        w = Walk(13,29,'MAP_CERULEAN_CITY_BIKE_SHOP',(5,8),'MAP_CERULEAN_CITY')
        w.go('R2 U3 R2')
        w.inspect()
        w.go('L2 D3 L2')
    w.leave()
    return w


SETUP = """
    WarpIntoMap();
    {
        static const u8 cases[][5] = {CASES};
        const u8 *row = cases[(gPilotCase-1) % ARRAY_COUNT(cases)];
        u16 i;
        if (row[1]) AddBagItem(ITEM_BIKE_VOUCHER, 1);
        if (row[2]) FlagSet(FLAG_GOT_BIKE_VOUCHER);
        if (row[3]) AddBagItem(ITEM_BICYCLE, 1);
        if (row[4]) FlagSet(FLAG_GOT_BICYCLE);
        if (row[0])
            for (i = 1; i < ITEMS_COUNT; i++)
                if (i != ITEM_BICYCLE && i != ITEM_BIKE_VOUCHER && ItemId_GetPocket(i) == POCKET_KEY_ITEMS)
                    AddBagItem(i, 1);
    }
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""

INPUT = """
    if (sCoastIndex == sStops[gPilotCase-1] + (gPilotCase <= CASE_COUNT ? 9 : 5) && sCoastFrames <= 630)
    {
        if (sCoastFrames == 1)
        {
            gPilotKeys = DPAD_UP;
            gPilotResult[20] = !CheckBagHasSpace(ITEM_BICYCLE, 1);
            gPilotResult[21] = BagGetQuantityByItemId(ITEM_BIKE_VOUCHER);
            gPilotResult[22] = FlagGet(FLAG_GOT_BIKE_VOUCHER);
            gPilotResult[23] = BagGetQuantityByItemId(ITEM_BICYCLE);
            gPilotResult[24] = FlagGet(FLAG_GOT_BICYCLE);
        }
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 145)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 121;
        }
        if (sCoastFrames == 275) gPilotShot = 125;
        if (sCoastFrames >= 160 && sCoastFrames % 18 == 0 && !field)
            gPilotKeys = (gPilotCase == 3 || gPilotCase == 4 || gPilotCase == 7) ? B_BUTTON : A_BUTTON;
        return;
    }
    if (sCoastIndex == sStops[gPilotCase]-1)
    {
        gPilotResult[25] = BagGetQuantityByItemId(ITEM_BIKE_VOUCHER);
        gPilotResult[26] = FlagGet(FLAG_GOT_BIKE_VOUCHER);
        gPilotResult[27] = BagGetQuantityByItemId(ITEM_BICYCLE);
        gPilotResult[28] = FlagGet(FLAG_GOT_BICYCLE);
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true',help='Use only a disposable build predating the Cerulean fix')
    parser.add_argument('--en',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'voucher'
    out.mkdir(exist_ok=True)
    paths = [visit(mauville).path for mauville in (False,True) for _ in CASES]
    if args.baseline:
        paths = paths[:1]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "item.h"\n#include "event_data.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK,anchor,INPUT.replace('CASE_COUNT',str(len(CASES)))+anchor)
    setup = '#include "game_settings.h"\n#include "item.h"\n'
    cases = ','.join('{'+','.join(map(str,row))+'}' for row in CASES)
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();',SETUP.replace('CASES',cases))
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)
    rows = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    for number,data in rows:
        before = CASES[(int(number)-1)%len(CASES)]
        after = before[1:] if before!=CASES[1] else (0,1,1,1)
        if args.baseline:
            after = (0,1,0,1)
        actual = tuple(bytes.fromhex(data)[20:29])
        print(number,'before',actual[:5],'after',actual[5:])
        if actual != before+after:
            raise RuntimeError((number,actual,before+after))


if __name__ == '__main__':
    main()
