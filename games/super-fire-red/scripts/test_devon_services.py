"""Interact with Devon staff and verify the Effort Ribbon on the actual party."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/'devon'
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
    hook = '#include "overworld.h"\n' + driver.replace_once(driver.HOOK, anchor, keys+anchor)
    party = PARTY
    if args.ptbr:
        party += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP, '    WarpIntoMap();', party)
    anchor = '    CalculatePlayerPartyCount();'
    setup = setup.replace(anchor, anchor+STATS.replace('SET_CASES','\n'.join(settings)),1)
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths,args.baseline)


if __name__ == '__main__':
    main()
