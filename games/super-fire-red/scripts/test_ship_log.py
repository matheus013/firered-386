"""Check the navigator after the fleet rescue, through the Birth Island case."""
import argparse
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import test_dewford_journey as driver
from test_hoenn_beacon import INPUT, NAVIGATOR
from test_victory_road import run_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('log-pre' if args.before else 'log-pt' if args.ptbr else 'log-en')
    out.mkdir(exist_ok=True)
    paths = [[NAVIGATOR, ('RIGHT', *NAVIGATOR)]] * (1 if args.before else 4)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    config = """
    VarSet(VAR_HOENN_STORY, 17);
    VarSet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, gPilotCase == 1 ? 4 : 5);
    FlagClear(FLAG_ENABLE_SHIP_BIRTH_ISLAND);
    FlagClear(FLAG_FOUGHT_DEOXYS);
    if (gPilotCase >= 3) FlagSet(FLAG_ENABLE_SHIP_BIRTH_ISLAND);
    if (gPilotCase == 4) FlagSet(FLAG_FOUGHT_DEOXYS);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = setup.rstrip().removesuffix('}') + config + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    if not args.before:
        # Compare only the dialogue area, excluding the transparent frame corners.
        frames = []
        for i in range(1, len(paths) + 1):
            with Image.open(out/f'sea-case{i}-step20.png') as shot:
                frames.append(shot.convert('RGB').crop((8, 118, 232, 154)).tobytes())
        assert len(set(frames)) == 4, 'Expected four different navigation hints'


if __name__ == '__main__':
    main()
