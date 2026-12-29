"""Verify the Azalea well survey in prepared mGBA scenes."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_johto_legends import TALK
from test_victory_road import run_paths

WELL = ('MAP_JOHTO_SLOWPOKE_WELL_B1F', 25, 26)
HOUSE = ('MAP_JOHTO_AZALEA_TOWN_HOUSE1', 5, 5)
SCENES = (HOUSE, WELL, HOUSE, WELL, WELL, HOUSE, HOUSE, WELL, HOUSE)

PREP = """

    VarSet(VAR_0x40F9, (gPilotCase - 1) / 2);
    if (gPilotCase == 9)
    {
        int i;
        VarSet(VAR_0x40F9, 2);
        for (i = 0; i < BAG_POKEBALLS_COUNT; ++i)
            gSaveBlock1Ptr->bagPocket_PokeBalls[i].itemId = ITEM_POKE_BALL;
    }
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
CHECK = """
            gPilotResult[13] = VarGet(VAR_0x40F9);
            gPilotResult[14] = BagGetQuantityByItemId(ITEM_NET_BALL);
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
    out = build / ('well69pre' if args.before else 'well69pt' if args.ptbr else 'well69en')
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
    rows = [bytes.fromhex(raw)[13] for _, raw in records]
    print(rows)
    assert rows == ([0] if args.before else [1,0,1,2,2,3,3,3,2])
    if not args.before:
        assert [bytes.fromhex(raw)[14] for _, raw in records] == [0,0,0,0,0,3,0,0,0]


if __name__ == '__main__':
    main()
