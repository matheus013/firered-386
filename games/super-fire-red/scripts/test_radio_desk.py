"""Exercise eight read-only handoffs at the Goldenrod radio desk in isolated mGBA scenes."""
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
    if (sCoastFrames < 390)
    {
        if (sCoastFrames == 45) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 75) gPilotKeys = A_BUTTON;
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
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('radio83pt' if args.ptbr else 'radio83en')
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n' + driver.HOOK
    for marker, body in [('            gPilotResult[0] = sCoastIndex;', CHECK),
                         ('    if (arrived && field && surf == step->surfing)', TALK)]:
        hook = driver.replace_once(hook, marker, body + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[RADIO] for _ in range(8)])
    if len({(out/f'sea-case{i}-step19.png').read_bytes() for i in range(1, 9)}) != 8:
        raise RuntimeError('Expected eight distinct directions')


if __name__ == '__main__':
    main()
