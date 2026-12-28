"""Check the post-May beacon quest at prepared story checkpoints, including a flash reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

DEVON = ('MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_1F', 2, 7)
ENGINEER = ('MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_1F', 10, 8)
NAVIGATOR = ('MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_2F', 7, 4)
MAY = ('MAP_HOENN_LITTLEROOT_TOWN_MAYS_HOUSE_2F', 8, 3)
# Dialogs start in front of each speaker. Only case 6 loads the preceding save.
CASES = [
    (DEVON, 4, 5),
    (ENGINEER, 5, 6),
    (NAVIGATOR, 6, 6),  # wrong signal
    (NAVIGATOR, 5, 5),  # skipped the engineer
    (NAVIGATOR, 6, 7),
    (NAVIGATOR, 7, 7),  # one-time reward after reset
    (DEVON, 3, 3),      # May still undefeated
    (MAY, 4, 4),
    (DEVON, 5, 5),
]

INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 500)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 165)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames == 190)
            gPilotKeys = gPilotCase == 3 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames == 320)
            gPilotShot = 22;
        if (sCoastFrames >= 360 && sCoastFrames % 12 == 0)
            gPilotKeys = B_BUTTON;
        return;
    }
"""

BOOT = """
    if (gPilotCase == 6)
    {
        if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK)
        {
            gPilotResult[7] = 8;
            gPilotStage = 3;
            return;
        }
        SetMainCallback2(CB2_ContinueSavedGame);
    }
    else
        SetMainCallback2(CB2_NewGame);
"""

CHECK = """
            static const u8 expected[] = {STATES};
            gPilotResult[8] = VarGet(VAR_HOENN_STORY);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_DIVE_BALL);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != ((gPilotCase == 5 || gPilotCase == 6) ? 3 : 0))
                gPilotResult[7] = 9;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 10;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('beacon-pre' if args.baseline else 'beacon')
    out.mkdir(exist_ok=True)
    paths = [[start, ('RIGHT' if start == NAVIGATOR else 'UP', *start)] for start, _, _ in CASES]
    hook = '#include "event_data.h"\n#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT+anchor)
    if not args.baseline:
        hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
        anchor = '            gPilotResult[0] = sCoastIndex;'
        check = CHECK.replace('STATES', ', '.join(str(end) for _, _, end in CASES))
        hook = driver.replace_once(hook, anchor, check+anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    states = ', '.join(str(start) for _, start, _ in CASES)
    config = '    static const u8 starts[] = {' + states + '};\n'
    config += '    VarSet(VAR_HOENN_STORY, starts[gPilotCase-1]);\n'
    config += '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n    {\n' + config + '    }')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
