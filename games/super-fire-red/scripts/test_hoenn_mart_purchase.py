"""Walk into both eastern Hoenn Marts, buy one Ultra Ball, close and leave."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths


def path(city, x, y):
    outside = ("MAP_HOENN_" + city, x, y)
    inside = outside[0] + "_MART"
    return [outside, *(("UP", inside, 4, row) for row in range(7, 2, -1)),
            *(("DOWN", inside, 4, row) for row in range(4, 8)), ("DOWN", *outside)]


# Before walking away from the counter, face left, talk to the clerk and use
# the first entry in the real shop. The original shop callback changes while
# browsing the inventory, so this poll runs before the field callback guard.
PURCHASE = r"""
    if (sCoastIndex == sStops[gPilotCase - 1] + 6 && !gPilotResult[8])
    {
        u32 money = GetMoney(&gSaveBlock1Ptr->money);
        u16 count = BagGetQuantityByItemId(ITEM_ULTRA_BALL);
        u16 price = ItemId_GetPrice(ITEM_ULTRA_BALL);
        gPilotKeys = 0;
        if (++sCoastFrames > 1800)
        {
            gPilotShot = 100;
            gPilotResult[7] = 2;
            gPilotStage = 3;
            return;
        }
        if (sCoastFrames == 1)
            gPilotKeys = DPAD_LEFT;
        if (sCoastFrames == 120)
            gPilotShot = 21;
        if (money == 10000)
        {
            if (sCoastFrames % 20 == 0)
                gPilotKeys = A_BUTTON;
            return;
        }
        if (!gPilotResult[9])
        {
            gPilotShot = 22;
            gPilotResult[9] = 1;
        }
        if (gMain.callback1 != CB1_Overworld || ArePlayerFieldControlsLocked()
            || ScriptContext_IsEnabled() || gPaletteFade.active)
        {
            if (sCoastFrames % 20 == 0)
                gPilotKeys = B_BUTTON;
            return;
        }
        if (!price || money + price != 10000 || count != 1 || !CheckHeap())
        {
            gPilotShot = 100;
            gPilotResult[7] = 3;
            gPilotStage = 3;
            return;
        }
        gPilotResult[8] = count;
        gPilotResult[10] = money;
        gPilotResult[11] = money >> 8;
        gPilotShot = 23;
        sCoastFrames = 0;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Provide a disposable GBA build with DEWFORD_ACTIVE unset")
    out = build / "mart"
    out.mkdir(exist_ok=True)
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\nextern bool32 CheckHeap(void);\n' + driver.HOOK
    anchor = "    if (gMain.callback1 != CB1_Overworld) return;"
    hook = driver.replace_once(hook, anchor, PURCHASE + anchor)
    setup = '#include "money.h"\n#include "nuzlocke.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = driver.replace_once(setup, "    WarpIntoMap();", """    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase > 2 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;""")
    paths = [path("MOSSDEEP_CITY", 37, 19), path("SOOTOPOLIS_CITY", 17, 30)]
    with patch.object(driver, "HOOK", hook), patch.object(driver, "SETUP", setup):
        run_paths(build, out, paths * 2)
    for case, raw in re.findall(r"case=(\d+) stage=3 text=([0-9a-f]+)", (out/"emulator.log").read_text()):
        row = bytes.fromhex(raw)
        if list(row[8:10]) != [1, 1]:
            raise RuntimeError("No purchase confirmation", case)
        print("Case", case, "Ultra Balls", row[8], "balance", int.from_bytes(row[10:12], "little"))


if __name__ == "__main__":
    main()
