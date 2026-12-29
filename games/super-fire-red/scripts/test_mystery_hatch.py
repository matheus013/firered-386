"""Receive Elm's Mystery Egg and run until it hatches naturally in his lab."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_story_hints import ELM
from test_victory_road import run_paths

STATE = """
#include "event_data.h"
#include "overworld.h"
#include "constants/game_stat.h"
EWRAM_DATA static u32 sEggPersonality = 0, sEggStart = 0, sEggCount = 0;
EWRAM_DATA static u16 sEggScene = 0;
EWRAM_DATA static u8 sEggPhase = 0, sEggRight = 0;
"""

# Dismiss the initial surprise text, sample the animation, and decline the nickname.
SCENE = """
    if (sEggPhase == 1 && GetGameStat(GAME_STAT_HATCHED_EGGS) != sEggCount && sEggScene < 650)
    {
        ++sEggScene;
        gPilotKeys = (sEggScene < 100 || sEggScene > 530) && sEggScene % 12 == 0 ? B_BUTTON : 0;
        if (sEggScene % 50 == 0 && sEggScene <= 600)
            gPilotShot = 111 + sEggScene / 50;
        return;
    }
"""

HATCH = """
    if (sCoastIndex == @HATCH && sEggPhase < 2)
    {
        struct Pokemon *egg = &gPlayerParty[1];
        if (sEggPhase == 0)
        {
            if (sCoastFrames == 50) gPilotKeys = DPAD_UP;
            if (sCoastFrames == 75 || sCoastFrames == 240) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 225) gPilotShot = 108;
            if (sCoastFrames == 490) gPilotShot = 109;
            if (!field && sCoastFrames >= 520 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
            if (sCoastFrames < 750 || !field) return;
            if (VarGet(VAR_0x40FE) != 4 || gPlayerPartyCount != 2
                || !GetMonData(egg, MON_DATA_IS_EGG)
                || GetMonData(egg, MON_DATA_SPECIES) != SPECIES_TOGEPI
                || GetMonData(egg, MON_DATA_FRIENDSHIP) != 10)
            {
                gPilotResult[7] = 51;
                gPilotStage = 3;
                return;
            }
            sEggStart = GetGameStat(GAME_STAT_STEPS);
            sEggCount = GetGameStat(GAME_STAT_HATCHED_EGGS);
            sEggPersonality = GetMonData(egg, MON_DATA_PERSONALITY);
            sEggPhase = 1;
            gPilotShot = 110;
        }
        sCoastFrames = 0;
        if (!field)
        {
            gPilotKeys = ++sCoastIdle % 12 == 0 ? B_BUTTON : 0;
            return;
        }
        if (GetGameStat(GAME_STAT_HATCHED_EGGS) == sEggCount)
        {
            if (GetGameStat(GAME_STAT_STEPS) - sEggStart > 2816)
            {
                gPilotResult[7] = 53;
                gPilotStage = 3;
            }
            if (x <= 1) sEggRight = TRUE;
            if (x >= 11) sEggRight = FALSE;
            gPilotKeys = B_BUTTON | (y < 6 ? DPAD_DOWN : sEggRight ? DPAD_RIGHT : DPAD_LEFT);
            return;
        }
        if (sEggScene == 0) return;
        {
            u32 steps = GetGameStat(GAME_STAT_STEPS) - sEggStart;
            gPilotResult[22] = steps;
            gPilotResult[23] = steps >> 8;
            // Ten full cycles and up to one partial cycle depending on previous steps.
            if (steps < 2560 || steps > 2816 || GetGameStat(GAME_STAT_HATCHED_EGGS) != sEggCount + 1
                || gPlayerPartyCount != 2 || GetMonData(egg, MON_DATA_IS_EGG)
                || GetMonData(egg, MON_DATA_SPECIES) != SPECIES_TOGEPI
                || GetMonData(egg, MON_DATA_PERSONALITY) != sEggPersonality)
                gPilotResult[7] = 52;
        }
        sEggPhase = 2;
        sCoastIdle = 0;
    }
    if (sCoastIndex == @HATCH && field && x != 6)
    {
        gPilotKeys = x < 6 ? DPAD_RIGHT : DPAD_LEFT;
        return;
    }
"""


def append_hatch(path, hook):
    assert tuple(path[-1][1:4] if len(path) > 1 else path[-1]) == ELM
    marker = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = driver.replace_once(hook, marker, SCENE + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, HATCH.replace('@HATCH', str(len(path))) + marker)
    path.extend([('DOWN', ELM[0], 6, 6), ('DOWN', ELM[0], 6, 7)])
    return STATE + hook


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build with DEWFORD_ACTIVE unset')
    out = build/'hatch'
    out.mkdir(exist_ok=True)
    path = [ELM]
    hook = append_hatch(path, driver.HOOK)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + """
    VarSet(VAR_JOHTO_STORY, 3);
    VarSet(VAR_HOENN_STORY, 4);
    VarSet(VAR_0x40FE, 3);
    FlagSet(FLAG_SYS_B_DASH);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
}
"""
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True, timeout=420)
    row = bytes.fromhex(re.search('stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    print('PASS Togepi hatched after', int.from_bytes(row[22:24], 'little'), 'steps, same personality and movement restored')


if __name__ == '__main__':
    main()
