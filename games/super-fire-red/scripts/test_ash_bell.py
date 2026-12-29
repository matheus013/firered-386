"""Exercise all 17 mountain NPCs and save/reload the optional bell quest in mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_hoenn_mountains import read_map
from test_victory_road import run_paths

STEVEN = 'MeteorFalls_StevensCave'
TOWER = 'MirageTower_4F'
GUARD = 'MtPyre_Summit'
# Name, main story, starting side quest state, expected side quest state, item count.
CASES = [
    (STEVEN, 4, 0, 0, 0),
    (STEVEN, 5, 0, 1, 0),
    (TOWER, 5, 1, 2, 0),
    (GUARD, 5, 2, 3, 0),
    (STEVEN, 5, 3, 4, 1),
    (STEVEN, 5, 4, 4, 1),  # Reload case 5 and ask again.
    (GUARD, 5, 2, 2, 0),  # Decline to remove the magnet.
    (GUARD, 5, 0, 0, 0),
    (TOWER, 5, 0, 0, 0),
    (STEVEN, 19, 0, 1, 0),
    (STEVEN, 9, 4, 4, 0),
    (STEVEN, 10, 4, 4, 0),
    (STEVEN, 19, 4, 4, 0),
    (STEVEN, 5, 3, 3, 999),  # Keep the reward pending while the stack is full.
]
for directory in sorted((driver.GAME / 'data/maps').glob('Hoenn_*')):
    if directory.name.startswith(('Hoenn_MeteorFalls_', 'Hoenn_MirageTower_', 'Hoenn_MtPyre_')):
        CASES.append((directory.name[6:], 5, 1, 2 if directory.name.endswith(TOWER) else 1, 0))


def path(name):
    area = read_map(name)
    actor, = [npc for npc in area['object_events'] if npc['script'].startswith('AshBell_')]
    start = (area['id'], actor['x'], actor['y'] + 1)
    return [start, ('UP', *start)]


INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 175)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (sCoastFrames == 200) gPilotKeys = gPilotCase == 4 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames == 340) gPilotShot = 22;
        if (!field && sCoastFrames >= 365 && sCoastFrames % 12 == 0)
            gPilotKeys = gPilotCase == 4 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames <= 490 || !field) return;
    }
"""
CHECK = """
            static const u8 story[] = {STORY};
            static const u8 expected[] = {FINAL};
            static const u16 items[] = {REWARD};
            gPilotResult[8] = VarGet(VAR_0x40E3);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_STAR_PIECE);
            if (VarGet(VAR_HOENN_STORY) != story[gPilotCase-1]) gPilotResult[7] = 11;
            if (gPilotResult[8] != expected[gPilotCase-1]) gPilotResult[7] = 12;
            if (BagGetQuantityByItemId(ITEM_STAR_PIECE) != items[gPilotCase-1]) gPilotResult[7] = 13;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK) gPilotResult[7] = 10;
            }
"""
SETUP = """
    {
        static const u8 story[] = {STORY};
        static const u8 quest[] = {START};
        VarSet(VAR_HOENN_STORY, story[gPilotCase-1]);
        VarSet(VAR_0x40E3, quest[gPilotCase-1]);
        if (gPilotCase == 14) AddBagItem(ITEM_STAR_PIECE, 999);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""


def expand(code):
    for i, token in enumerate(['STORY', 'START', 'FINAL', 'REWARD'], 1):
        code = code.replace('{' + token + '}', '{' + ','.join(str(row[i]) for row in CASES) + '}')
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build / ('bell-pt' if args.ptbr else 'bell')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n'
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    hook = driver.replace_once(hook, '    SetMainCallback2(CB2_NewGame);', BOOT)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, anchor, expand(CHECK) + anchor)
    setup = '#include "item.h"\n#include "constants/items.h"\n#include "game_settings.h"\n' + driver.SETUP
    config = expand(SETUP)
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n' + config)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path(row[0]) for row in CASES], timeout=300)


if __name__ == '__main__':
    main()
