"""Check the professors' handoff and joint research using the in-game dialogue."""
import argparse
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import test_dewford_journey as driver
from test_hoenn_beacon import INPUT
from test_story_hints import ELM, BIRCH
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
    out = build / ('report-pre' if args.before else 'report-pt' if args.ptbr else 'report-en')
    out.mkdir(exist_ok=True)
    scenes = [ELM, ELM, BIRCH, BIRCH] + [ELM, BIRCH] * 5
    paths = [[start, ('UP', *start)] for start in (scenes[:3] if args.before else scenes)]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    config = """
    VarSet(VAR_JOHTO_STORY, gPilotCase == 3 ? 0 : 3);
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x402E, 1);
    VarSet(VAR_0x402F, 3);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    {
        u16 f;
        for (f = FLAG_0x8F0; f <= FLAG_0x8FE; ++f)
            FlagSet(f);
    }
    if (gPilotCase == 4) FlagClear(FLAG_0x8F3);
    VarSet(VAR_HOENN_STORY, gPilotCase == 1 ? 0 : gPilotCase == 2 ? 10 : 17);
    if (gPilotCase >= 7) FlagSet(FLAG_0x8FF);
    else FlagClear(FLAG_0x8FF);
    if (gPilotCase <= 12) FlagSet(FLAG_SYS_GAME_CLEAR);
    else FlagClear(FLAG_SYS_GAME_CLEAR);
    VarSet(VAR_0x406D, gPilotCase > 12 ? 0 : gPilotCase >= 11 ? 2 : gPilotCase >= 9 ? 1 : 0);
    FlagClear(FLAG_HIDE_HOENN_BIRCH_LAB_BIRCH);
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
        assert frames[4::2] == frames[5::2], 'Professors disagree on the joint report'
        assert len(set(frames)) == 9, 'Expected four handoffs and five joint reports'


if __name__ == '__main__':
    main()
