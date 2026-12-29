"""Follow the Rocket backup transmitter in one continuous mGBA session."""
from pathlib import Path
from unittest.mock import patch
import argparse

import test_dewford_journey as driver
from test_hoenn_tram import route as tram
from test_jagged_pass import descent, CITY, AQUA
from test_hideout_walk import routes
from test_rocket_radio import ROUTES, plan
from test_victory_road import run_paths
from test_johto_relay import TECH
from test_mahogany_ferry import west
from test_whirl import KEYS


def walk(path, route, surf=0):
    for token in route.split():
        key, dx, dy = KEYS[token[0]]
        for _ in range(int(token[1:])):
            room, x, y = path[-1][1:4] if len(path) > 1 else path[0]
            path.append((key, room, x + dx, y + dy, surf))


def road():
    path = [('MAP_HOENN_SLATEPORT_CITY',28,13)]
    for direction, name, x, y, trail in [
        ('', '', 0, 0, 'L5 U3 L4 U10'),
        ('UP','ROUTE110',19,99,'U5 L2 U3 L1 U2 L3 U3 L3 U9 L1 U7 R22 U4 R1 U1 R1 U25 L24 U1 L4 U27 R6 U10 R1 U2'),
        ('UP','MAUVILLE_CITY',12,19,'R3 U4 R11 U9 L6 U1 L1 U5'),
        ('UP','ROUTE111',19,139,'U9 R1 U1 R1 U26 L1 U2 L1 U2 L1 U2 L1 U3 L2 U1 L3 U1 L1 U20 L1 U5 L4 U1 L6'),
        ('LEFT','ROUTE112',39,46,'L4 U1 L2 U1 L12 U10 R1 U1 R1 U2 R3 U3 R2'),
    ]:
        if direction:
            path.append((direction, 'MAP_HOENN_' + name, x, y))
        walk(path, trail)
    assert path[-1][1:4] == tram()[0]
    return path


def reverse(path):
    opposite = dict(LEFT='RIGHT', RIGHT='LEFT', UP='DOWN', DOWN='UP')
    return [(opposite[path[i][0]], *(path[i-1][1:] if i > 1 else path[0]))
            for i in range(len(path)-1, 0, -1)]

def volcano():
    inward, outward, *_ = routes()
    path = tram()[:17]
    walk(path,'R3 D4')
    trail = descent()
    start = trail.index(('UP', 'MAP_HOENN_MAGMA_HIDEOUT_1F',10,23))
    path.extend(trail[1:start+1])
    path.extend(inward[1:])
    valve = len(path)
    path.extend(outward[1:])
    end = trail.index(('DOWN', 'MAP_HOENN_JAGGED_PASS',16,19))
    path.extend(trail[start+1:end+1])
    walk(path,'R6 U4 L1 U5 L3 U2 L4 U2 L1 U1')
    path.append(('UP','MAP_HOENN_MT_CHIMNEY',20,41))
    walk(path,'U4 L3')
    path.extend(tram()[17:])
    return path, valve

def journey():
    start, legs = ROUTES['hideout']
    descent_steps = plan(start, legs[:3] + [(*legs[3][:4], '')])
    path = [TECH]
    path.extend((key, room, x, y, surf)
                for key, _, room, x, y, surf in descent_steps[len(descent_steps)//2:])
    # The relocated stairs at (3,21) are north of the sign at (2,22).
    # Approach from the south, then step east off the paired B1F landing.
    sign = path.index(("LEFT", "MAP_JOHTO_ROCKET_HIDEOUT_B2F", 2, 22, 0))
    path[sign:sign+3] = [
        ("UP", "MAP_JOHTO_ROCKET_HIDEOUT_B2F", 3, 21, 0),
        ("RIGHT", "MAP_JOHTO_ROCKET_HIDEOUT_B1F", 22, 20, 0),
    ]
    johto, boarding = west()
    assert path[-1][1:4] == johto[0]
    stops = {'OLIVINE': len(path) - 1 + boarding}
    path.extend(johto[1:])
    stops['TO_SLATE'] = len(path)
    path.append(('UP','MAP_HOENN_SLATEPORT_CITY_HARBOR',8,11))
    walk(path,'D1 R3 D2')
    path.append(('DOWN','MAP_HOENN_SLATEPORT_CITY',28,13))
    road_steps = road()
    path.extend(road_steps[1:])
    mountain, valve = volcano()
    stops['VALVE'] = len(path) - 1 + valve
    path.extend(mountain[1:])
    path.extend(reverse(road_steps))
    path.append(('UP','MAP_HOENN_SLATEPORT_CITY_HARBOR',11,14))
    walk(path,'U2 L3 U1')
    stops['TO_LILY'] = len(path)
    path.append(('UP',CITY+'_HARBOR',8,11))
    walk(path,'D1 R3 D2')
    path.append(('DOWN',CITY,12,33))
    walk(path,'L4 U6 R25 D6 R2 U1 R29')
    walk(path,'R8 U4 R1 U4 R1 U10 L4 U8',1)
    assert path[-1][1:4] == (CITY,70,6)
    path.extend(('UP',AQUA,13,y,int(y>=13)) for y in range(27,11,-1))
    aqua = list(routes())[2]
    path.extend(aqua[1:])
    stops['DOCK'] = len(path)
    path.extend(list(routes())[3][1:2])
    return path, stops


PREP = """
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_HOENN_STORY, 15);
    VarSet(VAR_0x40FC, 4);
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
}
"""

TALK = """
    if (sCoastIndex == @OLIVINE || sCoastIndex == @TO_SLATE || sCoastIndex == @TO_LILY)
    {
        if (!arrived)
        {
            if (sCoastFrames == 40) gPilotKeys = sCoastIndex == @OLIVINE ? DPAD_RIGHT : DPAD_UP;
            if (sCoastFrames == 65 || (sCoastFrames > 220 && sCoastFrames % 15 == 0)) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 200) gPilotShot = sCoastIndex == @OLIVINE ? 90 : sCoastIndex == @TO_SLATE ? 91 : 92;
            return;
        }
    }
    if (sCoastIndex == 1 || sCoastIndex == @VALVE || sCoastIndex == @DOCK)
    {
        u8 stage = sCoastIndex == 1 ? 1 : sCoastIndex == @VALVE ? 2 : 3;
        if (sCoastFrames == 50) gPilotKeys = stage == 1 ? DPAD_LEFT : DPAD_UP;
        if (sCoastFrames == 75 || sCoastFrames == 240) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 225) gPilotShot = 80 + stage;
        if (sCoastFrames == 490) gPilotShot = 84 + stage;
        if (!field && sCoastFrames >= 520 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames < 1100) return;
        gPilotResult[8] = VarGet(VAR_0x40FD);
        gPilotResult[9] = BagGetQuantityByItemId(ITEM_MAGNET);
        if (gPilotResult[8] != stage || gPilotResult[9] != (stage == 3))
            gPilotResult[7] = 15;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument("--language",choices=("en","ptbr"),default="ptbr")
    parser.add_argument("--long-name",action="store_true")
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build with DEWFORD_ACTIVE unset')
    out = build/'signal'
    out.mkdir(exist_ok=True)
    path, stops = journey()
    inputs = TALK
    for name, i in stops.items():
        inputs = inputs.replace('@' + name, str(i))
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK, anchor, inputs + anchor)
    hook = driver.replace_once(hook, 'sCoastIdle < 30', 'sCoastIdle < 18')
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    print(len(path)-1, stops, flush=True)
    if args.language == "en":
        setup = driver.replace_once(setup, "GAME_LANGUAGE_PTBR", "GAME_LANGUAGE_EN")
    if args.long_name:
        hook = driver.replace_once(hook, '_("TEST")', '_("WWWWWWW")')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build, out, [path], checkpoints=True, timeout=420)
    print('PASS continuous transmitter mission and Magnet reward')


if __name__ == '__main__':
    main()

