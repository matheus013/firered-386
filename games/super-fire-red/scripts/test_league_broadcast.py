"""Register a Hoenn title, walk out through Victory Road and broadcast in Johto."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_league import CITY, TEAM, plan
from test_hoenn_ports import LILY
from test_league_finale import HALL
from test_victory_road import LADDERS, run_paths
from test_whirl import KEYS
from test_ever_grande import cross_victory_road
from test_olivine_broadcast import CUT, johto
from test_johto_relay import HOST

# This fixture starts after both regional circuits, before the title is recorded.
REGIONAL_LEADERS = (
    'LEADER_ROXANNE', 'LEADER_BRAWLY', 'LEADER_WATTSON', 'LEADER_FLANNERY',
    'LEADER_NORMAN', 'LEADER_WINONA', 'LEADER_TATE_LIZA', 'LEADER_JUAN',
    'JOHTO_FALKNER', 'JOHTO_BUGSY', 'JOHTO_WHITNEY', 'JOHTO_MORTY',
    'JOHTO_CHUCK', 'JOHTO_JASMINE', 'JOHTO_PRYCE', 'JOHTO_CLAIR',
)


def hoenn():
    path = [HALL]
    stairs = plan()
    path.extend((key, room, x, y, surf) for key, _, room, x, y, surf in stairs[len(stairs)//2:])

    def walk(route, surf=0):
        for token in route.split():
            key, dx, dy = KEYS[token[0]]
            for _ in range(int(token[1:])):
                _, room, x, y, *_ = path[-1]
                path.append((key, room, x+dx, y+dy, surf))

    walk('R2 D10 R5 D11 L4 D1 L3')
    path.append(('UP', 'MAP_HOENN_VICTORY_ROAD_1F', 39, 5))
    ascent = [('UP', 'MAP', path[-1][1], 15, 40, 0)]
    cross_victory_road(ascent)
    opposite = {'UP':'DOWN','DOWN':'UP','LEFT':'RIGHT','RIGHT':'LEFT','A':'DOWN'}
    # A ladder triggers on entry. Reverse the pair of endpoints, not just
    # the direction keys, or the path expects a tile the player never stands on.
    ladders = {}
    for _, (_, *other), _, (_, *local) in LADDERS:
        ladders[tuple(local)] = other
        ladders[tuple(other)] = local
    for i in range(len(ascent)-2, 0, -1):
        _, _, room, x, y, surf = ascent[i-1]
        if i > 1 and ascent[i-1][1] == 'MAP' and room != ascent[i-2][2]:
            continue
        if ascent[i][1] == 'MAP' and room != ascent[i][2]:
            path.append((opposite[ascent[i+1][0]], *ladders[ascent[i][2:5]], 0))
        path.append((opposite[ascent[i][0]], room, x, y, surf))
    path.append(('DOWN', CITY, 18, 42))
    walk('D2 R2 D11')
    walk('D4', 1)
    path.append(('DOWN', CITY, 20, 68, 1))
    walk('D1 L3 D4 L1 D2 L14 U1 L2 U2', 1)
    path.append(('LEFT', 'MAP_HOENN_ROUTE128', 119, 32, 1))
    walk('L3 U2 L4 U1 L8 U1 L9 U2 L20 U1 L11 U2 L18 U2 L2 U6 L1 U2 L4 U1 L18 U5 L2 U7', 1)
    path.append(('UP', 'MAP_HOENN_ROUTE127', 19, 79, 1))
    walk('L1 U2 L1 U4 L1 U7 L5 U1 L1 U2 L1 U3 L1 U5 L1 U7 L7', 1)
    path.append(('LEFT', 'MAP_HOENN_ROUTE126', 79, 48, 1))
    walk('L14 U1 L1 U47', 1)
    path.append(('UP', 'MAP_HOENN_ROUTE124', 64, 79, 1))
    walk('U2 L6 U8 L1 U2 L2 U1 L2 U1 L1 U2 L7 U2 L1 U2 L1 U11 L4 U2 L3 U1 L8 U2 L8 U10 L11 U1 L1 U3 L6 U1 L2 U1', 1)
    path.append(('LEFT', LILY, 79, 17, 1))
    walk('L2 D1 L2 D4 L1 D2 L1 D4 L1 D4 L7', 1)
    walk('L30 D1 L2 U6 L25 D6 R4')
    path.append(('UP', LILY + '_HARBOR', 11, 14))
    walk('U2 L3 U1')
    board = len(path)
    path.append(('UP', 'MAP_JOHTO_OLIVINE_CITY', 32, 46))
    return path, board


PREP = """
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x402F, 3);
    VarSet(VAR_0x40FC, 4);
    VarSet(VAR_0x40FD, 3);
    VarSet(VAR_HOENN_STORY, 17);
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    FlagSet(FLAG_BADGE07_GET);
    FlagSet(FLAG_BADGE02_GET);
    SetMonMoveSlot(&gPlayerParty[0], MOVE_CUT, 1);
    AddBagItem(ITEM_HM07, 1);
    @WINS
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
}
"""

TALK = """
    if (step->group == MAP_GROUP(MAP_HOENN_VICTORY_ROAD_B2F) && step->map == MAP_NUM(MAP_HOENN_VICTORY_ROAD_B2F) && step->x == 9 && step->y == 10 && !arrived)
    {
        gPilotKeys = sCoastFrames == 1 ? DPAD_UP : (sCoastFrames % 16 == 1 ? A_BUTTON : 0);
        return;
    }
    if (sCoastIndex == 1 || sCoastIndex == @DJ)
    {
        if (sCoastFrames == 50) gPilotKeys = sCoastIndex == 1 ? DPAD_UP : DPAD_RIGHT;
        if (sCoastFrames == 75 || sCoastFrames == 240) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 225) gPilotShot = sCoastIndex == 1 ? 81 : 83;
        if (sCoastFrames == 490) gPilotShot = sCoastIndex == 1 ? 82 : 84;
        if (sCoastFrames < 1100)
        {
            if (!field && sCoastFrames >= 520 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
            return;
        }
        if (VarGet(VAR_HOENN_STORY) != (sCoastIndex == 1 ? 18 : 19))
            gPilotResult[7] = 15;
    }
    if (sCoastIndex == @BOARD && !arrived)
    {
        if (sCoastFrames == 30) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 50 || sCoastFrames == 270 || (sCoastFrames > 350 && sCoastFrames % 15 == 0)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 170) gPilotKeys = B_BUTTON;
        if (sCoastFrames == 255) gPilotShot = 86;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build/'title-trip3'
    out.mkdir(exist_ok=True)
    path, board = hoenn()
    path.extend(johto()[1:])
    dj = len(path)
    path.append(('DOWN',HOST[0],HOST[1],HOST[2]+1))
    talk = TALK.replace('@DJ', str(dj)).replace('@BOARD', str(board))
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, CUT+talk+anchor)
    hook = driver.replace_once(hook, 'sCoastIdle < 30', 'sCoastIdle < 18')
    flags = '\n'.join(f'    FlagSet(GetTrainerFlagId(TRAINER_{name}));'
                      for name in (*REGIONAL_LEADERS, *TEAM))
    setup = '#include "item.h"\n#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP.replace('@WINS', flags)
    print('Steps:', len(path)-1, 'Ferry:', board, 'DJ:', dj, flush=True)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True, timeout=420)
    print('PASS Hall registration, Victory Road, Lilycove ferry and Radio Tower announcement')


if __name__ == '__main__':
    main()
