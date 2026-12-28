"""Verify the Space Center relay and the shipyard reward after Rayquaza."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_hoenn_beacon import INPUT, BOOT, NAVIGATOR

LAB = ('MAP_HOENN_MOSSDEEP_CITY_SPACE_CENTER_2F', 10, 3)
CASES = [
    (LAB, 15, 16),
    (LAB, 15, 15),       # Rayquaza still at the tower
    (NAVIGATOR, 16, 16), # three flashes would mislead ships
    (NAVIGATOR, 15, 15),
    (NAVIGATOR, 16, 17),
    (NAVIGATOR, 17, 17), # reload the save, check reward is unique
    (LAB, 17, 17),
    (LAB, 14, 14),
]

CHECK = """
            static const u8 expected[] = {STATES};
            gPilotResult[8] = VarGet(VAR_HOENN_STORY);
            if (gPilotResult[8] != expected[gPilotCase-1])
                gPilotResult[7] = 9;
            if (BagGetQuantityByItemId(ITEM_PP_UP) != (gPilotCase == 5 || gPilotCase == 6))
                gPilotResult[7] = 11;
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
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    cases = [(LAB, 15, 15), (NAVIGATOR, 16, 16)] if args.baseline else CASES
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / (('relay-pre' if args.baseline else 'relay') + ('-pt' if args.ptbr else ''))
    out.mkdir(exist_ok=True)
    paths = [[start] if args.baseline else [start, ('RIGHT' if start == NAVIGATOR else 'UP', *start)] for start, _, _ in cases]
    hook = '#include "event_data.h"\n#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, ('' if args.baseline else INPUT)+anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    check = CHECK.replace('STATES', ', '.join(str(end) for _, _, end in cases))
    hook = driver.replace_once(hook, anchor, check+anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    states = ', '.join(str(start) for _, start, _ in cases)
    config = '    static const u8 starts[] = {' + states + '};\n'
    config += '    VarSet(VAR_HOENN_STORY, starts[gPilotCase-1]);\n'
    config += '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    config += '    if (gPilotCase != 2) FlagSet(FLAG_0x8F9);\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n    {\n' + config + '    }')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
