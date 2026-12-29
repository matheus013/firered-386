"""Instrumented S.S. Aqua signal mission branches, including a fresh flash reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

PORT = ('MAP_JOHTO_OLIVINE_CITY_PORT_INSIDE', 5, 4)
CABIN = ('MAP_JOHTO_SS_AQUA_1F_ROOM1', 2, 4)
MIRROR = ('MAP_JOHTO_SS_AQUA_2F_ROOM5', 5, 3)
CAPTAIN = ('MAP_JOHTO_SS_AQUA_CAPTAINS_OFFICE', 5, 5)
# Place, initial state, final state. Case 6 resumes case 5 from flash.
CASES = [
    (PORT, 0, 1), (CABIN, 1, 2), (MIRROR, 2, 3), (CAPTAIN, 3, 4),
    (PORT, 4, 5), (PORT, 5, 5), (PORT, 0, 0), (CAPTAIN, 3, 3),
    (CAPTAIN, 2, 2), (MIRROR, 1, 1), (PORT, 1, 1), (PORT, 2, 2),
    (PORT, 3, 3), (CAPTAIN, 4, 4), (PORT, 0, 0), (MIRROR, 4, 4),
    (PORT, 4, 4), (CABIN, 2, 2), (MIRROR, 3, 3),
]
# Each floor has navigational text followed by a hint for the current quest state.
for floor, x, y in [('1F', 8, 8), ('2F', 12, 11), ('3F', 7, 2), ('B1F', 12, 3)]:
    for stage in range(6):
        CASES.append((('MAP_JOHTO_SS_AQUA_' + floor + '_CORRIDOR', x, y), stage, stage))

INPUT = """
    if (sCoastIndex == sStops[gPilotCase-1] + 1 && sCoastFrames <= 860)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200) gPilotShot = 21;
        if (sCoastFrames == 225)
            gPilotKeys = (gPilotCase == 7 || gPilotCase == 8) ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 420)
        {
            if (gPilotCase >= 20 && field) gPilotResult[7] = 13;
            gPilotShot = 22;
        }
        if (!field && sCoastFrames >= 435 && sCoastFrames % 15 == 0)
            gPilotKeys = B_BUTTON;
        return;
    }
"""
CHECK = """
            static const u8 expected[] = {EXPECTED};
            if (VarGet(VAR_0x40CB) != expected[gPilotCase-1])
                gPilotResult[7] = 9;
            if (VarGet(VAR_0x40F8) != (gPilotCase == 15 ? 2 : 3))
                gPilotResult[7] = 10;
            if (BagGetQuantityByItemId(ITEM_BIG_PEARL) != (gPilotCase == 17 ? 999 : (gPilotCase == 5 || gPilotCase == 6)))
                gPilotResult[7] = 11;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 12;
            }
"""
PREP = """
    {
        static const u8 initial[] = {INITIAL};
        gSaveBlock2Ptr->optionsTextSpeed = 2;
        VarSet(VAR_0x40CB, initial[gPilotCase-1]);
        VarSet(VAR_0x40F8, gPilotCase == 15 ? 2 : 3);
        if (gPilotCase == 17) AddBagItem(ITEM_BIG_PEARL, 999);
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--before', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('aqua-before' if args.before else 'aqua-pt' if args.ptbr else 'aqua-en')
    out.mkdir(exist_ok=True)
    paths = [[start, ('DOWN' if start == CABIN else 'UP', *start)]
             for start, _, _ in CASES[:4 if args.before else len(CASES)]]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "save.h"\n#include "item.h"\n#include "event_data.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    if not args.before:
        hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
        marker = '            gPilotResult[0] = sCoastIndex;'
        check = CHECK.replace('EXPECTED', ','.join(str(c[2]) for c in CASES))
        hook = driver.replace_once(hook, marker, check + marker)
    setup = '#include "item.h"\n#include "constants/items.h"\n#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}')
    setup += PREP.replace('INITIAL', ','.join(str(c[1]) for c in CASES))
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, paths, baseline=args.before, timeout=300)
    if not args.before:
        for i in range(20, 44, 6):
            hints = {(out / f'sea-case{case}-step21.png').read_bytes() for case in range(i, i + 6)}
            if len(hints) != 6:
                raise RuntimeError(f'Missing contextual hints for cases {i} to {i + 5}')


if __name__ == '__main__':
    main()

