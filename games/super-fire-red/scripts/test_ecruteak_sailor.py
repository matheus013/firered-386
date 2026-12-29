"""Verify the Ecruteak sailor's response to the lighthouse mission in prepared mGBA scenes."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_johto_legends import TALK
from test_victory_road import run_paths

HOUSE = ('MAP_JOHTO_ECRUTEAK_CITY_HOUSE1', 5, 5)
SCENES = (HOUSE,) * 6

PREP = """
    VarSet(VAR_0x40F8, gPilotCase < 4 ? gPilotCase - 1 : 3);
    VarSet(VAR_0x40FB, gPilotCase == 5);
    if (gPilotCase == 6)
    {
        int i;
        for (i = 0; i < BAG_ITEMS_COUNT; ++i)
            gSaveBlock1Ptr->bagPocket_Items[i].itemId = ITEM_POTION;
    }
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
CHECK = """
            gPilotResult[13] = VarGet(VAR_0x40FB);
            gPilotResult[14] = BagGetQuantityByItemId(ITEM_THUNDER_STONE);
            gPilotResult[15] = VarGet(VAR_0x40F8);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('jo70pre' if args.before else 'jo70pt' if args.ptbr else 'jo70en')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n' + driver.HOOK
    for anchor, code in [('    if (arrived && field && surf == step->surfing)', TALK),
                         ('            gPilotResult[0] = sCoastIndex;', CHECK)]:
        hook = driver.replace_once(hook, anchor, code+anchor)
    setup = '#include "game_settings.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n'+PREP+
        ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[start] for start in (SCENES[:1] if args.before else SCENES)])
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [list(bytes.fromhex(raw)[13:16]) for _, raw in records]
    print(rows)
    assert rows == ([[0, 0, 0]] if args.before else [
        [0, 0, 0], [0, 0, 1], [0, 0, 2], [1, 1, 3], [1, 0, 3], [0, 0, 3]])
    if not args.before:
        assert len({(out / f'sea-case{i}-step20.png').read_bytes() for i in range(1, 6)}) == 5


if __name__ == '__main__':
    main()
