"""Check the Mt Chimney and Seafloor valve quest at prepared story checkpoints, including a flash reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

from test_hoenn_beacon import INPUT, BOOT

SUMMIT = ('MAP_HOENN_MT_CHIMNEY',13,7)
VALVES = ('MAP_HOENN_SEAFLOOR_CAVERN_ROOM9',18,43)
CASES = [
    (SUMMIT, 8, 8),
    (SUMMIT, 9, 10),
    (VALVES, 10, 10),  # opening the red valve is wrong
    (VALVES, 9, 9),
    (VALVES, 10, 11),
    (VALVES, 11, 11),  # load prior save, no duplicate
    (SUMMIT, 11, 11),
    (SUMMIT, 10, 10),
]

CHECK = """
            static const u8 expected[] = {STATES};
            gPilotResult[8] = VarGet(VAR_HOENN_STORY);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_SHELL_BELL);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != ((gPilotCase == 5 || gPilotCase == 6) ? 1 : 0))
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
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('valve-pt' if args.ptbr else 'valve')
    out.mkdir(exist_ok=True)
    paths = [[start, ('UP', *start)] for start, _, _ in CASES]
    hook = '#include "event_data.h"\n#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT+anchor)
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
