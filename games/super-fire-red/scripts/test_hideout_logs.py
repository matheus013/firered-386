"""Check the Magma and Aqua shipment quest at prepared story checkpoints, including a flash reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

from test_hoenn_beacon import INPUT, BOOT

from test_jagged_pass import MAGMA, AQUA

LOG = (MAGMA, 10, 23)
CRATE = (AQUA, 13, 12)
CASES = [
    (LOG, 10, 10),
    (LOG, 11, 12),
    (LOG, 12, 12),
    (CRATE, 11, 11),
    (CRATE, 12, 13),
    (CRATE, 13, 13),  # continue the save made in case 5
    (LOG, 13, 13),
]

VALVE = ('MAP_HOENN_MAGMA_HIDEOUT_4F', 12, 22)
DOCK = ('MAP_HOENN_AQUA_HIDEOUT_B2F', 25, 20)
DEPTHS = [
    (VALVE, 12, 12),
    (VALVE, 13, 14),
    (VALVE, 14, 14),
    (DOCK, 13, 13),
    (DOCK, 14, 15),
    (DOCK, 15, 15),  # continue on the second basement floor
    (VALVE, 15, 15),
]

CHECK = """
            static const u8 expected[] = {STATES};
            gPilotResult[8] = VarGet(VAR_HOENN_STORY);
            if (gPilotResult[8] != expected[gPilotCase-1])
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
    parser.add_argument('--depths', action='store_true')
    args = parser.parse_args()
    cases = DEPTHS if args.depths else CASES
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / (('depths' if args.depths else 'logs') + ('-pt' if args.ptbr else ''))
    out.mkdir(exist_ok=True)
    paths = [[start, ('UP', *start)] for start, _, _ in cases]
    hook = '#include "event_data.h"\n#include "save.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT+anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    check = CHECK.replace('STATES', ', '.join(str(end) for _, _, end in cases))
    hook = driver.replace_once(hook, anchor, check+anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    states = ', '.join(str(start) for _, start, _ in cases)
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
