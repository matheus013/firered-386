"""Climb three Johto towers and try both quizzes and the restored lighthouse quiz."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

DOORS = [
    ('MAP_JOHTO_VIOLET_CITY', 30, 14, 'MAP_JOHTO_SPROUT_TOWER'),
    ('MAP_JOHTO_GOLDENROD_CITY', 16, 23, 'MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER'),
    ('MAP_JOHTO_OLIVINE_CITY', 39, 50, 'MAP_JOHTO_OLIVINE_CITY_LIGHTHOUSE'),
]


def climb(city, x, y, tower):
    street = (city, x, y)
    lobby, gallery, top = (tower + suffix for suffix in ('_1F', '_2F', '_3F'))
    path = [street, ('UP', lobby, 6, 8)]

    def walk(key, distance):
        for _ in range(distance):
            _, room, a, b = path[-1]
            a += (key == 'RIGHT') - (key == 'LEFT')
            b += (key == 'DOWN') - (key == 'UP')
            path.append((key, room, a, b))

    walk('RIGHT', 4)
    walk('UP', 5)
    walk('LEFT', 1)
    walk('UP', 1)
    path.append(('RIGHT', gallery, 3, 2))
    walk('RIGHT', 6)
    path.append(('RIGHT', top, 3, 2))
    walk('DOWN', 4)
    walk('RIGHT', 3)
    stop = len(path)
    walk('LEFT', 3)
    walk('UP', 4)
    path.append(('LEFT', gallery, 9, 2))
    walk('LEFT', 6)
    path.append(('LEFT', lobby, 9, 2))
    walk('DOWN', 1)
    walk('RIGHT', 1)
    walk('DOWN', 5)
    walk('LEFT', 4)
    path.append(('DOWN', *street))
    return path, stop


QUIZ = """
    if (sCoastIndex == sStops[gPilotCase-1] + QUIZ_STOP && sCoastFrames < 490)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 220 || sCoastFrames == 400)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sCoastFrames == 220 ? 81 : 82;
        }
        if (sCoastFrames == 240) gPilotKeys = gPilotCase <= 3 ? A_BUTTON : B_BUTTON;
        if (sCoastFrames >= 420 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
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
    out = build/'towers'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build, out, [[door[:3]] for door in DOORS], True)
        return
    paths, stops = zip(*(climb(*door) for door in DOORS))
    assert len(set(stops)) == 1
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, QUIZ.replace('QUIZ_STOP', str(stops[0])) + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    setup = driver.replace_once(setup, '    WarpIntoMap();', '''
    WarpIntoMap();
    // Before the remedy is delivered, Jasmine gives directions instead of a quiz.
    if (gPilotCase == 3 || gPilotCase == 6)
        VarSet(VAR_0x40F8, 3);
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('LANGUAGE_TEST', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths * 2)
    for i in (1, 2, 3):
        assert (out/f'sea-case{i}-step81.png').read_bytes() != (out/f'sea-case{i+3}-step81.png').read_bytes()


if __name__ == '__main__':
    main()
