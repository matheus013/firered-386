"""Exercise Elm's gym tracker in prepared mGBA scenes before and after Silver."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import INPUT
from test_victory_road import run_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled build')
    out = build / 'elm-leader-pc'
    out.mkdir(exist_ok=True)
    start = ('MAP_JOHTO_NEW_BARK_TOWN_LAB', 3, 5)
    paths = [[start, ('UP', *start)] for _ in range(10)]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    config = """
    {
        int i;
        GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
        VarSet(VAR_JOHTO_STORY, gPilotCase == 1 ? 2 : 3);
        for (i = 0; i < 8; i++)
        {
            u16 flag = GetTrainerFlagId(TRAINER_JOHTO_FALKNER + i);
            if (i + 2 < gPilotCase)
                FlagSet(flag);
            else
                FlagClear(flag);
        }
    }
"""
    setup = setup.rstrip().removesuffix('}') + config + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    frames = {(out/f'sea-case{i}-step20.png').read_bytes() for i in range(1, 11)}
    if len(frames) != 10:
        raise RuntimeError(f'Expected 10 separate responses, saw {len(frames)}')
    print('PASS initial PC, eight gym hints and completion')


if __name__ == '__main__':
    main()
