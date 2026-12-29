"""Exercise the optional Hoenn distress call in a disposable mGBA build."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hideout_logs import INPUT
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths


POWER = ('MAP_HOENN_NEW_MAUVILLE_INSIDE', 13, 14)
SHIP = ('MAP_HOENN_ABANDONED_SHIP_CAPTAINS_OFFICE', 6, 5)
HIGH = ('MAP_HOENN_SHOAL_CAVE_HIGH_TIDE_INNER_ROOM', 12, 7)
LOW = ('MAP_HOENN_SHOAL_CAVE_LOW_TIDE_ICE_ROOM', 12, 11)
TERRA = ('MAP_HOENN_TERRA_CAVE_END', 13, 12)
MARINE = ('MAP_HOENN_MARINE_CAVE_END', 16, 10)
CASES = [
    (POWER, 0, 1), (SHIP, 1, 2), (HIGH, 2, 3), (TERRA, 3, 4),
    (POWER, 5, 6), (POWER, 6, 6),  # real flash reload, no duplicate reward
    (MARINE, 4, 5), (LOW, 2, 3), (LOW, 3, 3), (SHIP, 0, 0),
    (TERRA, 2, 2), (MARINE, 1, 1), (POWER, 4, 4), (POWER, 5, 5),
]
CHECK = """
            static const u8 expected[] = {STATES};
            gPilotResult[8] = VarGet(VAR_0x40CC);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                BagGetQuantityByItemId(ITEM_DIVE_BALL) != (gPilotCase == 14 ? 999 :
                                    gPilotCase == 5 || gPilotCase == 6 ? 5 : 0))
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
    parser.add_argument("build", type=Path)
    parser.add_argument("--before", action="store_true")
    parser.add_argument("--ptbr", action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / "pokefirered.elf").exists() or driver.ACTIVE:
        parser.error("Use a disposable compiled copy with DEWFORD_ACTIVE unset")
    out = build / ("signal-before" if args.before else "signal-pt" if args.ptbr else "signal")
    out.mkdir(exist_ok=True)
    paths = [[start] if args.before else [start, ('UP', *start)] for start, _, _ in CASES]
    if args.before:
        run_paths(build, out, paths, baseline=True)
        return
    anchor = '    if (arrived && field && surf == step->surfing)'
    headers = '#include "item.h"\n#include "constants/items.h"\n'
    hook = headers + '#include "event_data.h"\n#include "save.h"\n'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    check = CHECK.replace('STATES', ', '.join(str(end) for _, _, end in CASES))
    hook = driver.replace_once(hook, anchor, check + anchor)
    setup = headers + '#include "game_settings.h"\n' + driver.SETUP
    states = ', '.join(str(start) for _, start, _ in CASES)
    config = '    static const u8 starts[] = {' + states + '};\n'
    config += '    VarSet(VAR_0x40CC, starts[gPilotCase-1]);\n'
    config += '    if (gPilotCase == 14) AddBagItem(ITEM_DIVE_BALL, 999);\n'
    config += '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n    {\n' + config + '    }')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
