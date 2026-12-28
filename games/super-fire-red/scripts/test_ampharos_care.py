"""Verify the Olivine lighthouse medicine relay in prepared mGBA scenes."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_johto_legends import TALK
from test_victory_road import run_paths

TOWER = ('MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE_3F', 6, 6)
HOUSE = ('MAP_JOHTO_CIANWOOD_CITY_HOUSE2', 4, 5)
SCENES = (TOWER, HOUSE, TOWER, HOUSE, HOUSE, TOWER, HOUSE, TOWER)

PREP = """

    VarSet(VAR_0x40F8, (gPilotCase - 1) / 2);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
CHECK = """
            gPilotResult[13] = VarGet(VAR_0x40F8);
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
    out = build / ('jo68pre' if args.before else 'jo68pt' if args.ptbr else 'jo68en')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n' + driver.HOOK
    for anchor, code in [('    if (arrived && field && surf == step->surfing)', TALK),
                         ('            gPilotResult[0] = sCoastIndex;', CHECK)]:
        hook = driver.replace_once(hook, anchor, code+anchor)
    setup = '#include "game_settings.h"\nextern volatile u32 gPilotCase;\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n'+PREP+
        ('    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n' if args.ptbr else ''))
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[start] for start in SCENES])
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    rows = [bytes.fromhex(raw)[13] for _, raw in records]
    print(rows)
    assert rows == ([0,0,1,1,2,2,3,3] if args.before else [1,0,1,2,2,3,3,3])


if __name__ == '__main__':
    main()
