"""Ask both professors about the current objectives and check their post-quest dialogue."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import INPUT
from test_victory_road import run_paths

ELM = ('MAP_JOHTO_NEW_BARK_TOWN_LAB', 6, 4)
BIRCH = ('MAP_HOENN_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB', 6, 5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('hints-pt' if args.ptbr else 'hints-en')
    out.mkdir(exist_ok=True)
    paths = [[start, ('UP', *start)] for start in [ELM] * 12 + [BIRCH] * 20]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    config = """
    VarSet(VAR_JOHTO_STORY, 3);
    VarSet(VAR_0x402D, gPilotCase <= 3 ? gPilotCase - 1 : 3);
    FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
    FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    if (gPilotCase >= 5) FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
    if (gPilotCase >= 6) FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    VarSet(VAR_0x402E, gPilotCase >= 7);
    if (gPilotCase >= 8)
    {
        FlagSet(FLAG_0x8F0);
        FlagSet(FLAG_0x8F1);
        FlagSet(FLAG_0x8F2);
    }
    if (gPilotCase >= 9) FlagSet(FLAG_0x8F3);
    if (gPilotCase >= 10) FlagSet(FLAG_0x8F4);
    if (gPilotCase >= 11) FlagSet(FLAG_0x8F7);
    if (gPilotCase >= 12) FlagSet(FLAG_0x8F8);
    VarSet(VAR_HOENN_STORY, gPilotCase < 13 ? 4 : gPilotCase >= 24 ? 15 : gPilotCase - 9);
    if (gPilotCase >= 25) FlagSet(FLAG_0x8F5);
    if (gPilotCase >= 26) FlagSet(FLAG_0x8F6);
    if (gPilotCase >= 27) FlagSet(FLAG_0x8F9);
    if (gPilotCase >= 28) FlagSet(FLAG_0x8FA);
    if (gPilotCase >= 29) FlagSet(FLAG_0x8FB);
    if (gPilotCase >= 30) FlagSet(FLAG_0x8FC);
    if (gPilotCase >= 31) FlagSet(FLAG_0x8FD);
    if (gPilotCase >= 32) FlagSet(FLAG_0x8FE);
    FlagClear(FLAG_HIDE_HOENN_BIRCH_LAB_BIRCH);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    # Apply the scene after the journey fixture marks all route trainers defeated.
    setup = setup.rstrip().removesuffix('}') + config + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    for first, count in ((1, 12), (13, 20)):
        frames = {(out/f'sea-case{i}-step20.png').read_bytes() for i in range(first, first+count)}
        assert len(frames) == count, first


if __name__ == '__main__':
    main()
