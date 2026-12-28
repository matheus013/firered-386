"""Verify Mt. Moon's counterpart, the full bag and repeat visits in mGBA."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_fossil_dig import DESERT
from test_johto_legends import TALK
from test_victory_road import run_paths

PREP = """
    if (gPilotCase == 2 || gPilotCase == 4 || gPilotCase == 5) FlagSet(FLAG_GOT_DOME_FOSSIL);
    if (gPilotCase == 3) FlagSet(FLAG_GOT_HELIX_FOSSIL);
    if (gPilotCase == 4) FlagSet(FLAG_HIDE_HOENN_UNDERPASS_FOSSIL);
    if (gPilotCase == 5)
    {
        int i;
        for (i = 0; i < BAG_ITEMS_COUNT; ++i)
            gSaveBlock1Ptr->bagPocket_Items[i].itemId = ITEM_POTION;
        for (i = 0; i < BAG_KEYITEMS_COUNT; ++i)
            gSaveBlock1Ptr->bagPocket_KeyItems[i].itemId = ITEM_BICYCLE;
    }
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
CHECK = """
            gPilotResult[13] = FlagGet(FLAG_HIDE_HOENN_UNDERPASS_FOSSIL);
            gPilotResult[14] = CheckBagHasItem(ITEM_HELIX_FOSSIL, 1);
            gPilotResult[15] = CheckBagHasItem(ITEM_DOME_FOSSIL, 1);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('fossil-pt' if args.ptbr else 'fossil')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n' + driver.HOOK
    for anchor, code in [('    if (arrived && field && surf == step->surfing)', TALK),
                         ('            gPilotResult[0] = sCoastIndex;', CHECK)]:
        hook = driver.replace_once(hook, anchor, code+anchor)
    setup = '#include "game_settings.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n'+PREP+
        ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[(DESERT, 132, 11)]] * 5)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[13:16]) for _, raw in records]
    print(rows)
    assert rows == [[0,0,0], [1,1,0], [1,0,1], [1,0,0], [0,0,0]]


if __name__ == '__main__':
    main()
