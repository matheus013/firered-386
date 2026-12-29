"""Play from Vermilion through Elm's starter and Silver to Mr. Pokemon in one session.

The Kanto clear is prepared, with level 100 leads and boosted speed and special
attack for automated double battles. No Johto victories or quest stages are set.
"""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_egg_study import study
from test_victory_road import run_paths
from test_whirl import KEYS


def journey():
    town = 'MAP_JOHTO_NEW_BARK_TOWN'
    path = [('MAP_VERMILION_CITY', 23, 30), ('LEFT', town, 24, 13)]
    stops = {}

    def walk(route):
        room, x, y = path[-1][1:4]
        for leg in route.split():
            key, dx, dy = KEYS[leg[0]]
            for _ in range(int(leg[1:])):
                x += dx
                y += dy
                path.append((key, room, x, y))

    walk('L14 U3')
    path.append(('UP', town+'_LAB', 6, 12))
    walk('U8')
    stops['ELM'] = len(path)
    walk('D1 R2')
    stops['BALL'] = len(path)
    walk('L2 D7')
    path.append(('DOWN', town, 10, 10))
    walk('L4 U3')
    stops['RIVAL'] = len(path)
    walk('D3 R4')
    stops['WON'] = len(path)
    outward, _ = study()
    door = outward.index(('UP', town, 10, 10))
    opposite = {'UP': 'DOWN', 'DOWN': 'UP', 'LEFT': 'RIGHT', 'RIGHT': 'LEFT'}
    for i in range(door, 1, -1):
        path.append((opposite[outward[i][0]], *outward[i-1][1:]))
    path.append(('UP', *outward[0]))
    stops['HOST'] = len(path)
    walk('D1')
    return path, stops


TALK = """
    if (sCoastIndex == 1 && !arrived)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_LEFT;
        if (sCoastFrames == 20) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 200) gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 230) gPilotShot = 80;
        if (sCoastFrames == 240 || (sCoastFrames > 320 && sCoastFrames % 15 == 0))
            gPilotKeys = A_BUTTON;
        return;
    }
    if (sCoastIndex == @ELM || sCoastIndex == @BALL)
    {
        if (sCoastFrames == 40) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 65 || (sCoastFrames >= 260 && sCoastFrames % 10 < 3))
            gPilotKeys = A_BUTTON;
        if (sCoastFrames == 250) gPilotShot = sCoastIndex == @ELM ? 81 : 82;
        if (sCoastFrames == 520) gPilotShot = sCoastIndex == @ELM ? 83 : 84;
        if (sCoastFrames < 270 || !field) return;
        gPilotKeys = 0;
        if (VarGet(VAR_JOHTO_STORY) != (sCoastIndex == @ELM ? 1 : 2))
            gPilotResult[7] = 20;
    }
    if (sCoastIndex == @RIVAL && !gPilotResult[10])
    {
        if (sCoastFrames == 40) gPilotKeys = DPAD_RIGHT;
        if (sCoastFrames == 65 || (sCoastFrames > 230 && sCoastFrames % 10 < 3))
            gPilotKeys = A_BUTTON;
        if (sCoastFrames == 220) gPilotShot = 85;
        return;
    }
    if (sCoastIndex == @HOST)
    {
        if (sCoastFrames == 40) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 65 || sCoastFrames == 245) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 220) gPilotShot = 90;
        if (sCoastFrames > 460 && !field && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames < 900) return;
        if (VarGet(VAR_0x40FE) != 1) gPilotResult[7] = 22;
    }
    if (sCoastIndex == @WON)
    {
        if (VarGet(VAR_JOHTO_STORY) != 3 || !FlagGet(GetTrainerFlagId(TRAINER_BRENDAN))
            || !gPilotResult[10] || GetMonData(&gPlayerParty[2], MON_DATA_SPECIES) != SPECIES_CHIKORITA)
            gPilotResult[7] = 21;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists():
        parser.error('Use a disposable compiled copy')
    out = build / 'johto'
    out.mkdir(exist_ok=True)
    path, stops = journey()
    actions = TALK
    for name, index in stops.items():
        actions = actions.replace('@'+name, str(index))
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "event_data.h"\n#include "constants/trainers.h"\n#include "battle_setup.h"\n' + driver.replace_once(driver.HOOK, anchor, actions + anchor)
    hook = driver.replace_once(hook, 'sCoastIdle < 30', 'sCoastIdle < 18')
    hook = driver.replace_once(hook, 'if (sCoastFrames > 26000)', '''if (sCoastFrames == 480) gPilotShot = 88;
        if (sCoastFrames == 7500) gPilotShot = 89;
        if (sCoastFrames > 26000)''')
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + """
    CreateMon(&gPlayerParty[1], SPECIES_KYOGRE, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    SetMonMoveSlot(&gPlayerParty[1], MOVE_WATER_SPOUT, 0);
    SetMonMoveSlot(&gPlayerParty[0], MOVE_SWIFT, 0);
    EliteFour_ApplyFacilityTraining(&gPlayerParty[1]);
    {
        u16 item = ITEM_LEPPA_BERRY;
        u16 power = 3000;
        u8 i;
        for (i = 0; i < 2; ++i)
        {
            SetMonData(&gPlayerParty[i], MON_DATA_SPEED, &power);
            SetMonData(&gPlayerParty[i], MON_DATA_SPATK, &power);
            SetMonData(&gPlayerParty[i], MON_DATA_HELD_ITEM, &item);
        }
    }
    FlagSet(FLAG_SYS_GAME_CLEAR);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
}
"""
    print(stops, len(path), flush=True)
    with patch.object(driver, 'ACTIVE', True), patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [path], checkpoints=True, timeout=420)
    row = bytes.fromhex(re.search('stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    battles, wins, trainers, wild = row[8:12]
    if battles != wins or trainers < 1 or trainers + wild != battles:
        raise AssertionError((battles, wins, trainers, wild))
    print(f'PASS {len(path)-1} commands, {trainers} trainer and {wild} wild victories')


if __name__ == '__main__':
    main()
