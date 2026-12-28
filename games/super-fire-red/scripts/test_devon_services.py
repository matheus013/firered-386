"""Interact with Devon staff and verify the Effort Ribbon on the actual party."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths
from test_hoenn_landmarks import R, DEV

# The same desk can be visited with a different party in each independent run.
# Each entry gives floor, player coordinates, total EVs and friendship.
CASES = [
    (1, 2, 7, 0, 70),
    (1, 15, 6, 0, 70),
    (2, 6, 6, 0, 10),
    (2, 6, 6, 0, 150),
    (2, 6, 6, 0, 220),
    (2, 6, 6, 0, 255),
    (2, 10, 6, 509, 70),
    (2, 10, 6, 510, 70),
    (3, 3, 6, 509, 70),
    (3, 3, 6, 510, 70),
]

PARTY = """
    WarpIntoMap();
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""

STATS = """
    {
        u8 max = 252, extra, friendship;
        u16 evs;
        switch (gPilotCase)
        {
SET_CASES
        default: evs = 0; friendship = 70; break;
        }
        SetMonData(gPlayerParty, MON_DATA_FRIENDSHIP, &friendship);
        if (evs)
        {
            extra = evs - 504;
            SetMonData(gPlayerParty, MON_DATA_HP_EV, &max);
            SetMonData(gPlayerParty, MON_DATA_ATK_EV, &max);
            SetMonData(gPlayerParty, MON_DATA_DEF_EV, &extra);
        }
    }
"""

KEYS = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 480)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25 || sCoastFrames == 255) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 165 || sCoastFrames == 405)
        {
            u32 award = AWARD;
            if (field != NO_STAFF) gPilotResult[7] = 4;
            if (GetMonData(gPlayerParty, MON_DATA_EFFORT_RIBBON) != award
                || GetGameStat(GAME_STAT_RECEIVED_RIBBONS) != award)
                gPilotResult[7] = 5;
            gPilotShot = sCoastFrames == 165 ? 21 : 22;
        }
        if (((sCoastFrames >= 180 && sCoastFrames < 235) || sCoastFrames >= 420)
            && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def tour():
    """Visit the five staff members on foot and return by the same stairs."""
    start = (R, 11, 16)
    path = [start, ('UP', DEV+'1F', 5, 8)]
    stops = []

    def walk(keys):
        for key in keys:
            _, room, x, y = path[-1]
            direction, dx, dy = {'U': ('UP', 0, -1), 'D': ('DOWN', 0, 1),
                                 'L': ('LEFT', -1, 0), 'R': ('RIGHT', 1, 0)}[key]
            path.append((direction, room, x+dx, y+dy))

    walk('ULLL')
    stops.append(len(path))
    walk('R'*13+'U')
    stops.append(len(path))
    walk('LUUUU')
    path.append(('UP', DEV+'2F', 14, 2))
    walk('LLDDDDLL')
    stops.append(len(path))
    walk('LLLL')
    stops.append(len(path))
    walk('LLUUUULL')
    path.append(('UP', DEV+'3F', 2, 2))
    walk('DDDDR')
    stops.append(len(path))
    walk('LUUUU')
    path.append(('UP', DEV+'2F', 2, 2))
    walk('R'*12)
    path.append(('UP', DEV+'1F', 14, 2))
    walk('DDDDD'+'L'*9+'D')
    path.append(('DOWN', *start))
    return path, stops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--tour', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable GBA build with DEWFORD_ACTIVE unset')
    if args.tour and args.baseline:
        parser.error('The tour requires the installed staff')
    out = build/('devon-tour' if args.tour else 'devon')
    out.mkdir(exist_ok=True)
    paths, settings, awards = [], [], []
    for i,(floor,x,y,evs,friendship) in enumerate(CASES,1):
        area = f'MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_{floor}F'
        paths.append([(area,x,y),('UP',area,x,y)])
        settings.append(f'        case {i}: evs = {evs}; friendship = {friendship}; break;')
        if floor == 3 and evs == 510:
            awards.append(f'gPilotCase == {i}')
    anchor = '    if (arrived && field && surf == step->surfing)'
    keys = KEYS.replace('AWARD', '0' if args.baseline else ' || '.join(awards))
    keys = keys.replace('NO_STAFF', 'TRUE' if args.baseline else 'FALSE')
    if args.tour:
        path, stops = tour()
        paths = [path, path]
        settings = ['        case 1: evs = 509; friendship = 220; break;',
                    '        case 2: evs = 510; friendship = 220; break;']
        keys = KEYS.replace('NO_STAFF', 'FALSE').replace(
            'AWARD', f'gPilotCase == 2 && stop == {stops[-1]}')
        keys = keys.replace('sCoastIndex == sStops[gPilotCase - 1] + 1',
                            'visit < ARRAY_COUNT(visits)')
        keys = keys.replace('sCoastFrames == 165 ? 21 : 22',
                            '90 + 2 * visit + (sCoastFrames == 405)')
        keys = '''
    {
        static const u16 visits[] = {STOPS};
        u16 stop = sCoastIndex - sStops[gPilotCase - 1];
        u16 visit;
        for (visit = 0; visit < ARRAY_COUNT(visits); ++visit)
            if (visits[visit] == stop)
                break;
        '''.replace('STOPS', ', '.join(map(str,stops))) + keys + '\n    }\n'
    hook = '#include "overworld.h"\n' + driver.replace_once(driver.HOOK, anchor, keys+anchor)
    party = PARTY
    if args.ptbr:
        party += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP, '    WarpIntoMap();', party)
    anchor = '    CalculatePlayerPartyCount();'
    setup = setup.replace(anchor, anchor+STATS.replace('SET_CASES','\n'.join(settings)),1)
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths,args.baseline)
    if args.tour:
        for case in (1, 2):
            for shot in range(89, 99):
                assert (out/f'sea-case{case}-step{shot}.png').is_file(), (case,shot)


if __name__ == '__main__':
    main()
