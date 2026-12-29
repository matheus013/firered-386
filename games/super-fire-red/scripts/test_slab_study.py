"""Verify Scorched Slab and Alph choices, clues and replay states in mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

INPUT = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 100) {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (!field && sCoastFrames >= 120 && sCoastFrames % 60 == 0)
        {
            // Advance the first page, decline three dots, then confirm four.
            gPilotKeys = (gPilotCase == 2 || ((gPilotCase == 10 || gPilotCase == 11) && sCoastFrames == 120) || (gPilotCase == 4 && sCoastFrames == 180))
                ? B_BUTTON : A_BUTTON;
        }
        if (sCoastFrames == 240) gPilotShot = 22;
        if (sCoastFrames <= 720 || !field) return;
    }
"""

CHECK = """
            if (gPilotCase >= 9 && gPilotCase <= 12 &&
                !FlagGet(FLAG_ALPH_GLYPH_1 + gPilotCase - 9))
                gPilotResult[7] = 10;
            if (BagGetQuantityByItemId(ITEM_STAR_PIECE) != (gPilotCase == 13)
                || FlagGet(FLAG_ALPH_ARCHIVE) != (gPilotCase >= 13))
                gPilotResult[7] = 11;
            gPilotResult[8] = BagGetQuantityByItemId(ITEM_SUN_STONE);
            gPilotResult[9] = FlagGet(FLAG_SLAB_STUDY);
            if (gPilotResult[8] != (gPilotCase == 1)
                || gPilotResult[9] != (gPilotCase == 1 || gPilotCase == 3)
                || FlagGet(FLAG_ALPH_TABLET) != (gPilotCase == 4 || gPilotCase == 6 || gPilotCase == 8 || gPilotCase >= 13))
                gPilotResult[7] = 9;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('slab-pt' if args.ptbr else 'slab-en')
    out.mkdir(exist_ok=True)
    start = ('MAP_HOENN_SCORCHED_SLAB', 7, 6)
    lab = ('MAP_JOHTO_RUINS_OF_ALPH_LAB', 4, 6)
    tablet = ('MAP_JOHTO_RUINS_OF_ALPH_LAB', 6, 6)
    # Correct, incorrect and already solved for each researcher, then both tablet states.
    paths = [[pos, ('UP', *pos)] for pos in [start]*3 + [lab]*3 + [tablet]*2]
    for i, (x, y) in enumerate([(12, 6), (11, 5), (12, 6), (7, 4)], 1):
        room = (f'MAP_JOHTO_RUINS_OF_ALPH_WORDS_ROOM{i}', x, y)
        paths.append([room, ('UP', *room)])
    paths.extend([[lab, ('UP', *lab)]] * 2)
    anchor = '    if (arrived && field && surf == step->surfing)'
    includes = '#include "event_data.h"\n#include "constants/flags.h"\n'
    hook = includes + '#include "item.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, anchor, CHECK + anchor)
    setup = includes + '#include "game_settings.h"\n' + driver.SETUP
    config = '    if (gPilotCase == 3) FlagSet(FLAG_SLAB_STUDY);\n'
    config += '    if (gPilotCase == 6 || gPilotCase == 8) FlagSet(FLAG_ALPH_TABLET);\n'
    config += """
    if (gPilotCase >= 13)
    {
        FlagSet(FLAG_ALPH_TABLET);
        FlagSet(FLAG_ALPH_GLYPH_1);
        FlagSet(FLAG_ALPH_GLYPH_2);
        FlagSet(FLAG_ALPH_GLYPH_3);
        FlagSet(FLAG_ALPH_GLYPH_4);
    }
    if (gPilotCase == 14) FlagSet(FLAG_ALPH_ARCHIVE);
"""
    config += '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n' + config)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
