"""Exercise the help and save-retry overlays in mGBA with a disposable build."""
from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths


DECL = """
#include "malloc.h"
#include "save.h"
#include "save_failed_screen.h"
#include "help_system.h"
extern bool32 CheckHeap(void);
EWRAM_DATA static void *sBlocks[8] = {0};
EWRAM_DATA static u8 sBlockCount = 0;
EWRAM_DATA static u16 *sReference = NULL;
"""

CHECK = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 250)
    {
        bool8 retry = gPilotCase == 2 || gPilotCase == 4;
        bool8 pressure = gPilotCase == 3 || gPilotCase == 4;
        u16 i;
        u16 *tiles = (u16 *)BG_CHAR_ADDR(3);
        if (sCoastFrames == 1)
        {
            sReference = TryAlloc(BG_CHAR_SIZE);
            if (!sReference || !gMain.vblankCallback)
            {
                gPilotResult[7] = 2;
                gPilotStage = 3;
                return;
            }
            if (pressure)
            {
                while (sBlockCount < ARRAY_COUNT(sBlocks))
                {
                    sBlocks[sBlockCount] = TryAlloc(BG_CHAR_SIZE);
                    if (!sBlocks[sBlockCount]) break;
                    ++sBlockCount;
                }
            }
            CpuCopy16(tiles, sReference, BG_CHAR_SIZE);
            gPilotShot = 21;
            if (retry)
            {
                gDamagedSaveSectors = 0; // exercise recovery UI without writing any sector
                DoSaveFailedScreen(SAVE_NORMAL);
            }
            else
            {
                HelpSystem_Enable();
                gSaveBlock2Ptr->optionsButtonMode = OPTIONS_BUTTON_MODE_HELP;
                gPilotKeys = L_BUTTON;
            }
        }
        if (sCoastFrames == 40)
        {
            gPilotShot = 22;
            if ((gMain.vblankCallback == NULL) != (retry || !pressure))
                gPilotResult[7] = 3;
        }
        if (sCoastFrames == 70 && (retry || !pressure)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 110 && !retry && !pressure) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 150 && !retry && !pressure) gPilotKeys = L_BUTTON;
        if (sCoastFrames == 190 && !retry && !pressure) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 250)
        {
            gPilotShot = 23;
            for (i = 0; i < BG_CHAR_SIZE/2; ++i)
                if (sReference[i] != tiles[i])
                {
                    gPilotResult[7] = 4;
                    gPilotResult[21] = i;
                    gPilotResult[22] = i >> 8;
                    break;
                }
            if (!gMain.vblankCallback) gPilotResult[7] = 5;
            while (sBlockCount)
                Free(sBlocks[--sBlockCount]);
            Free(sReference);
            if (!CheckHeap()) gPilotResult[7] = 6;
        }
        return;
    }
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/'overlay-test'
    out.mkdir(exist_ok=True)
    room = 'MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_3F'
    path = [(room,3,6),('DOWN',room,3,7),('UP',room,3,6)]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = DECL + driver.replace_once(driver.HOOK,anchor,CHECK+anchor)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,[path]*4)


if __name__ == '__main__':
    main()
