"""Enter four Hoenn houses from town, talk, cancel and walk back to the door."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

SERVICES = [
    ('FallarborTown_MoveRelearnersHouse',4,4),
    ('LilycoveCity_MoveDeletersHouse',4,4),
    ('SlateportCity_NameRatersHouse',7,5),
    ('VerdanturfTown_FriendshipRatersHouse',3,4),
]


def path_for(name,x,y):
    maps = driver.GAME/'data/maps'
    house = json.loads((maps/f'Hoenn_{name}/map.json').read_text())
    town = json.loads((maps/f'Hoenn_{name.split("_")[0]}/map.json').read_text())
    door = town['warp_events'][int(house['warp_events'][0]['dest_warp_id'])]
    assert door['dest_map'] == house['id']
    start = (town['id'],door['x'],door['y']+1)
    area = house['id']
    path = [start,('UP',area,3,7)]
    for pos in range(4,x+1):
        path.append(('RIGHT',area,pos,7))
    for pos in range(6,y,-1):
        path.append(('UP',area,x,pos))
    stop = len(path)
    for pos in range(y+2,8):
        path.append(('DOWN',area,x,pos))
    for pos in range(x-1,2,-1):
        path.append(('LEFT',area,pos,7))
    path.append(('DOWN',*start))
    return path,stop


PROBE = """
bool8 ServicePartyMenuVisible(void)
{
    return gMain.callback2 == CB2_UpdatePartyMenu;
}
"""

TALK = """
    if (sCoastIndex == sStops[gPilotCase-1] + sServiceStop[gPilotCase-1] && !gPilotResult[8])
    {
        bool8 needsParty = gPilotCase != 4;
        bool8 apply = gPilotCase >= 5;
        gPilotKeys = 0;
        if (++sCoastFrames > 1600)
        {
            gPilotShot = 100;
            gPilotResult[7] = 4;
            gPilotStage = 3;
            return;
        }
        if (sCoastFrames == 1) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 150)
        {
            gPilotShot = 21;
            if (!ArePlayerFieldControlsLocked()) gPilotResult[7] = 5;
        }
        if (ServicePartyMenuVisible())
        {
            if (++gPilotResult[9] == 45) gPilotShot = 22;
            if (gPilotResult[9] >= 60 && sCoastFrames % 16 == 0) gPilotKeys = apply ? A_BUTTON : B_BUTTON;
            return;
        }
        if (sCoastFrames < 170) return;
        if (gMain.callback1 != CB1_Overworld || ArePlayerFieldControlsLocked()
            || ScriptContext_IsEnabled() || gPaletteFade.active)
        {
            if (sCoastFrames % 16 == 0)
                gPilotKeys = apply || (needsParty && !gPilotResult[9]) ? A_BUTTON : B_BUTTON;
            return;
        }
        if ((needsParty && gPilotResult[9] < 60) || (!needsParty && gPilotResult[9])
            || BagGetQuantityByItemId(ITEM_BIG_MUSHROOM) != (gPilotCase == 5 ? 0 : 1)
            || GetMonData(gPlayerParty, MON_DATA_MOVE1) != (gPilotCase == 6 ? MOVE_TACKLE : MOVE_SURF)
            || (gPilotCase == 5 && !GetMonData(gPlayerParty, MON_DATA_MOVE2))
            || (gPilotCase == 6 && GetMonData(gPlayerParty, MON_DATA_MOVE2)))
            gPilotResult[7] = 6;
        gPilotResult[8] = 1;
        sCoastFrames = 0;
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
        parser.error('Use a disposable game copy with DEWFORD_ACTIVE unset')
    out = build/'services'
    out.mkdir(exist_ok=True)
    cases = SERVICES if args.baseline else SERVICES + SERVICES[:2]
    paths,stops = zip(*(path_for(*s) for s in cases))
    if args.baseline:
        run_paths(build,out,paths,True)
        return
    hook = ('#include "item.h"\n#include "constants/items.h"\n#include "constants/moves.h"\n'
            'extern bool8 ServicePartyMenuVisible(void);\nstatic const u8 sServiceStop[] = {'
            + ','.join(map(str,stops))+'};\n')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook += driver.replace_once(driver.HOOK,anchor,TALK+anchor)
    init = ('    WarpIntoMap();\n    AddBagItem(ITEM_BIG_MUSHROOM, 1);\n'
            '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;')
    if args.ptbr:
        init += '\n    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);'
    setup = '#include "game_settings.h"\n#include "item.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();',init)
    setup = setup.replace('    CalculatePlayerPartyCount();', """
    CalculatePlayerPartyCount();
    if (gPilotCase >= 5)
    {
        u16 move2 = gPilotCase == 6 ? MOVE_TACKLE : MOVE_NONE;
        u16 empty = MOVE_NONE;
        SetMonData(gPlayerParty, MON_DATA_MOVE2, &move2);
        SetMonData(gPlayerParty, MON_DATA_MOVE3, &empty);
        SetMonData(gPlayerParty, MON_DATA_MOVE4, &empty);
    }
""",1)
    source = build/'src/party_menu.c'
    original = source.read_bytes()
    try:
        source.write_bytes(original + PROBE.encode())
        with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
            run_paths(build,out,paths)
    finally:
        source.write_bytes(original)


if __name__ == '__main__':
    main()
