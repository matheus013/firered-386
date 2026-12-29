"""Walk from Vermilion to Devon via Birch and May with live battles and boosted stats."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths
from test_whirl import KEYS


def journey():
    town = 'MAP_HOENN_LITTLEROOT_TOWN'
    path = [('MAP_VERMILION_CITY', 23, 30), ('LEFT', town, 11, 14)]
    stops = {}

    def walk(route):
        _, room, x, y = path[-1]
        for token in route.split():
            key, dx, dy = KEYS[token[0]]
            for _ in range(int(token[1:])):
                x += dx
                y += dy
                path.append((key, room, x, y))

    # Birch's scripted movement takes the player from the border to (11,15).
    walk('U14')
    path.append(('UP', 'MAP_HOENN_ROUTE101', 11, 15))
    walk('L4')
    stops['BAG'] = len(path)
    walk('R4 D4')
    path.append(('DOWN', town, 11, 0))
    walk('D9 R3')
    path.append(('UP', town+'_MAYS_HOUSE_1F', 2, 8))
    walk('U5')
    path.append(('UP', town+'_MAYS_HOUSE_2F', 1, 2))
    walk('D1 R7')
    stops['MAY'] = len(path)
    walk('L7 U1')
    path.append(('UP', town+'_MAYS_HOUSE_1F', 2, 3))
    walk('D5')
    path.append(('DOWN', town, 14, 9))
    walk('L3 U9')
    for direction, room, x, y, route in (
        ('UP','ROUTE101',11,19,'U5 L4 U4 R6 U1 R2 U7 L4 U2'),
        ('UP','OLDALE_TOWN',11,19,'U8 L11'),
        ('LEFT','ROUTE102',49,11,'L13 D3 L2 D1 L2 U1 L1 U1 L6 U6 L7 U2 L16 D1 L2'),
        ('LEFT','PETALBURG_CITY',29,16,'L2 U3 L4 U1 L23'),
        ('LEFT','ROUTE104',39,62,'U1 L4 U1 L2 U2 L4 U2 L2 U7 L1 U2 L1 U5 L10 U1 L4 U2'),
        ('UP','PETALBURG_WOODS',17,38,'U5 L4 U1 L4 U8 R17 U8 L19 U7 R5 U3 R2'),
        ('UP','ROUTE104',10,30,'U8 R20 U6 L4 U1 L1 U15 L6'),
        ('UP','RUSTBORO_CITY',19,59,'U9 R1 U29 L4 U1 L1 U1 L1 U3 L3'),
        ('UP','RUSTBORO_CITY_DEVON_CORP_1F',5,8,'U1 L3'),
    ):
        path.append((direction, 'MAP_HOENN_'+room, x, y))
        walk(route)
    stops['DEVON'] = len(path)
    walk('R1')
    return path, stops


TALK = """
    if (sCoastIndex == 1 && !arrived)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_LEFT;
        if (sCoastFrames == 20 || sCoastFrames == 240 || (sCoastFrames > 300 && sCoastFrames % 15 == 0))
            gPilotKeys = A_BUTTON;
        if (sCoastFrames == 180) gPilotShot = 71;
        return;
    }
    if (sCoastIndex == @BAG || sCoastIndex == @MAY || sCoastIndex == @DEVON)
    {
        u8 target = sCoastIndex == @BAG ? 3 : sCoastIndex == @MAY ? 4 : 5;
        if (VarGet(VAR_HOENN_STORY) < target)
        {
            if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
            if (sCoastFrames == 35 || (sCoastFrames > 200 && sCoastFrames % 12 == 0)) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 190) gPilotShot = 70 + target;
            return;
        }
    }
    gPilotResult[20] = VarGet(VAR_HOENN_STORY);
    gPilotResult[21] = gPlayerPartyCount;
    if (gPlayerPartyCount == 3 && GetMonData(&gPlayerParty[2], MON_DATA_SPECIES) == SPECIES_TREECKO)
        gPilotResult[22] = 1;
"""
PREP = """
    // Only the post-Kanto ferry gate is unlocked. Hoenn progression starts at zero.
    FlagSet(FLAG_SYS_GAME_CLEAR);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    {
        u16 power = 3000;
        u8 slot;
        for (slot = 0; slot < 2; slot++)
        {
            struct Pokemon *mon = &gPlayerParty[slot];
            SetMonMoveSlot(mon, slot ? MOVE_HEAT_WAVE : MOVE_SWIFT, 0);
            SetMonData(mon, MON_DATA_ATK, &power);
            SetMonData(mon, MON_DATA_SPATK, &power);
            SetMonData(mon, MON_DATA_SPEED, &power);
        }
    }
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists():
        parser.error('Use a disposable build')
    out = build/'hoenn-arrival'
    out.mkdir(exist_ok=True)
    path, stops = journey()
    talk = TALK
    for name, i in stops.items():
        talk = talk.replace('@'+name, str(i))
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = '#include "constants/opponents.h"\n#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, talk + anchor)
    hook = driver.replace_once(hook, '        gPilotResult[16] = species;', '''
        if (gPilotResult[8] == 1 && species == SPECIES_ZIGZAGOON)
            gPilotResult[23] = 1;
        if ((gBattleTypeFlags & BATTLE_TYPE_DOUBLE) && gTrainerBattleOpponent_A == TRAINER_MAY_2)
            gPilotResult[24] = 1;
        if (sCoastFrames == 380 || sCoastFrames == 800)
            gPilotShot = 80 + gPilotResult[8] * 2 + (sCoastFrames == 800);
        gPilotResult[16] = species;''')
    hook = driver.replace_once(hook, 'sCoastIdle < 30', 'sCoastIdle < 18')
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup), patch.object(driver, 'ACTIVE', True):
        run_paths(build, out, [path], checkpoints=True, timeout=300)
    row = bytes.fromhex(re.search(r'stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    # Story 5, three party members, Treecko, first Zigzagoon, May double battle.
    if row[20:25] != bytes([5, 3, 1, 1, 1]) or row[8] != row[9] or not (row[10] and row[11]):
        raise RuntimeError(('Unexpected Hoenn progression', list(row[:25])))
    print('PASS Vermilion to Devon:', len(path)-1, 'commands,', row[10], 'trainers,', row[11], 'wild battles')


if __name__ == '__main__':
    main()
