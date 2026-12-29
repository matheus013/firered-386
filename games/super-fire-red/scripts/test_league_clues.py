"""Check that the League clues reflect actual progress without advancing it."""
import argparse
from pathlib import Path
from unittest.mock import patch
from PIL import Image

import test_dewford_journey as driver
from test_hoenn_beacon import INPUT
from test_johto_relay import HOST
from test_story_hints import BIRCH, ELM
from test_victory_road import run_paths

SCENES = [(HOST, 'RIGHT'), ((ELM[0], 3, 11), 'UP'), ((BIRCH[0], 9, 9), 'UP')]
SETUP = """
    VarSet(VAR_JOHTO_STORY, 3);
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x402F, 3);
    VarSet(VAR_0x40FC, 4);
    VarSet(VAR_0x40FD, gPilotCase <= 9 ? (gPilotCase - 1) / 3 : 3);
    VarSet(VAR_HOENN_STORY, gPilotCase <= 9 ? 18 : 17);
    FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_SIDNEY));
    FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_PHOEBE));
    FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_GLACIA));
    FlagSet(GetTrainerFlagId(TRAINER_ELITE_FOUR_DRAKE));
    FlagSet(GetTrainerFlagId(TRAINER_LEADER_WALLACE));
    if (gPilotCase <= 11) FlagClear(GetTrainerFlagId(TRAINER_ELITE_FOUR_GLACIA));
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    FlagSet(FLAG_GOT_JOHTO_AIDE_POTION);
    FlagSet(FLAG_GOT_JOHTO_AIDE_BALLS);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy')
    out = build / ('clues76pre' if args.before else 'clues76pt' if args.ptbr else 'clues76en')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n' + driver.HOOK
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, INPUT + anchor)
    anchor = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, anchor, """
            if (VarGet(VAR_0x40FD) != (gPilotCase <= 9 ? (gPilotCase - 1) / 3 : 3)
                || VarGet(VAR_HOENN_STORY) != (gPilotCase <= 9 ? 18 : 17))
                gPilotResult[7] = 16;
""" + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + SETUP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    paths = [[start, (key, *start)] for start, key in SCENES * 3 + SCENES[1:] * 2]
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, paths)
    if not args.before:
        texts = []
        for i in range(1, len(paths)+1):
            with Image.open(out/f'sea-case{i}-step20.png') as shot:
                # The DJ uses red ink, the assistants blue. Compare glyph masks.
                text = shot.convert('RGB').crop((12,121,228,151))
                texts.append(text.convert('L').point(lambda x: 255 if x > 240 else 0).tobytes())
        assert texts[0:9:3] == texts[1:9:3] == texts[2:9:3]
        assert texts[9::2] == texts[10::2]
        assert len(set(texts)) == 5


if __name__ == '__main__':
    main()
