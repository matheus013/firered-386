"""Exercise the Goldenrod radio desk and Olivine sailor in isolated mGBA scenes."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_vermilion_bulletin import RADIO
from test_victory_road import run_paths

PREP = """
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    VarSet(VAR_0x40FD, 3);
    VarSet(VAR_HOENN_STORY, gPilotCase == 1 ? 18 : 19);
    VarSet(VAR_REGIONAL_REPORTS, gPilotCase < 2 ? 0 : gPilotCase < 6 ? gPilotCase-2 : 4);
    VarSet(VAR_SLATEPORT_BULLETIN, gPilotCase >= 7 ? 6 : 0);
    VarSet(VAR_OLIVINE_BULLETIN, gPilotCase == 8 ? 4 : 0);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 660)
    {
        if (sCoastFrames == TURN_FRAME) gPilotKeys = DPAD_UP;
        if (sCoastFrames == TALK_FRAME) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 210) gPilotShot = 20;
        if (sCoastFrames >= 235 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
CHECK = """
            if (VarGet(VAR_HOENN_STORY) != (gPilotCase == 1 ? 18 : 19)
                || VarGet(VAR_REGIONAL_REPORTS) != (gPilotCase < 2 ? 0 : gPilotCase < 6 ? gPilotCase-2 : 4)
                || VarGet(VAR_SLATEPORT_BULLETIN) != (gPilotCase >= 7 ? 6 : 0)
                || VarGet(VAR_OLIVINE_BULLETIN) != (gPilotCase == 8 ? 4 : 0)
                || VarGet(VAR_VERMILION_BULLETIN))
                gPilotResult[7] = 15;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--olivine', action='store_true', help='Check the Olivine epilogue sailor')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / (('olivine85' if args.olivine else 'radio83') + ('pt' if args.ptbr else 'en'))
    target = ('MAP_JOHTO_OLIVINE_CITY', 11, 45) if args.olivine else RADIO
    count = 4 if args.olivine else 8
    prep, check = PREP, CHECK
    # Approach the roaming sailor before he takes his first step.
    turn, interact = (2, 15) if args.olivine else (45, 75)
    talk = TALK.replace('TURN_FRAME', str(turn)).replace('TALK_FRAME', str(interact))
    if args.olivine:
        # Unfinished broadcast, both reports, keepers, crew.
        state = 'gPilotCase < 2 ? 0 : gPilotCase < 6 ? gPilotCase-2 : 4'
        prep = driver.replace_once(prep, state, 'gPilotCase + 1')
        check = driver.replace_once(check, state, 'gPilotCase + 1')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n' + driver.HOOK
    for marker, body in [('            gPilotResult[0] = sCoastIndex;', check),
                         ('    if (arrived && field && surf == step->surfing)', talk)]:
        hook = driver.replace_once(hook, marker, body + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + prep
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[target] for _ in range(count)])
    if len({(out/f'sea-case{i}-step19.png').read_bytes() for i in range(1, count + 1)}) != count:
        raise RuntimeError(f'Expected {count} distinct directions')


if __name__ == '__main__':
    main()
