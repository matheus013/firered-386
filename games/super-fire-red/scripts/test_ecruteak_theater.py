"""Watch the Ecruteak performance, test both guide routes and decline a rename."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths
from test_goldenrod_store import walk

CITY = 'MAP_JOHTO_ECRUTEAK_CITY'
DOORS = [(CITY,39,41), (CITY,39,23)]


def visit(stage, keys):
    street = DOORS[0 if stage else 1]
    path = [street, ('UP', CITY+'_THEATER', 6, 14) if stage else ('UP', CITY+'_SAGE_OFFICE_1', 4, 7)]
    walk(path, keys)
    walk(path, keys[::-1].translate(str.maketrans('UR','DL')))
    path.append(('DOWN', *street))
    return path


SCENES = """
    if (sCoastIndex == sStops[gPilotCase-1] + (gPilotCase <= 2 ? 6 : gPilotCase <= 4 ? 7 : 4)
        && sCoastFrames < 630)
    {
        bool8 theater = gPilotCase <= 2;
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 140)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 81;
        }
        if (theater)
        {
            if (sCoastFrames == 165) gPilotKeys = A_BUTTON;
            if (sCoastFrames >= 174 && sCoastFrames <= 270 && (sCoastFrames-174)%8 == 0)
                gPilotShot = 84 + (sCoastFrames-174)/8;
            if (sCoastFrames == 385) gPilotShot = 82;
        }
        if (sCoastFrames == (theater ? 410 : 205))
            gPilotKeys = (gPilotCase == 1 || gPilotCase == 3) ? A_BUTTON : B_BUTTON;
        if (sCoastFrames == 545)
        {
            if (field) gPilotResult[7] = 5;
            gPilotShot = 83;
        }
        if (sCoastFrames >= 565 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled game copy with DEWFORD_ACTIVE unset')
    out = build/'theater'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build, out, [[door] for door in DOORS], True)
        return
    paths = [visit(True, 'UUUU')]*2 + [visit(False, 'URRRU')]*2 + [visit(False, 'UU')]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, SCENES+anchor)
    setup = '#include "game_settings.h"\n'+driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', '''
    WarpIntoMap();
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('LANGUAGE_TEST', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    for i in (1,3):
        assert (out/f'sea-case{i}-step82.png').read_bytes() != (out/f'sea-case{i+1}-step82.png').read_bytes()
    assert len({(out/f'sea-case1-step{i}.png').read_bytes() for i in range(83,95)}) >= 4


if __name__ == '__main__':
    main()
