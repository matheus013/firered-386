"""Cross the Goldenrod Underground in both directions with friendship and herb checks."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths
from test_goldenrod_store import walk
from test_johto_services import SHOP

CITY = 'MAP_JOHTO_GOLDENROD_CITY'
TUNNEL = CITY + '_UNDERGROUND'
NORTH, SOUTH = TUNNEL + '_NORTH', TUNNEL + '_SOUTH'
DOORS = [(CITY, 20, 13), (CITY, 21, 39)]


def cross(north):
    start, end = DOORS if north else DOORS[::-1]
    first, last = (NORTH, SOUTH) if north else (SOUTH, NORTH)
    path = [start, ('UP', first, 6, 8)]
    walk(path, 'UURUU')
    path.append(('LEFT', TUNNEL, 4 if north else 3, 3 if north else 28))
    walk(path, 'D'*6 if north else 'U'*6)
    stop = len(path)
    walk(path, 'L'+'D'*19 if north else 'U'*19+'R')
    path.append(('LEFT' if north else 'RIGHT', last, 7, 4))
    walk(path, 'DDLDD')
    path.append(('DOWN', *end))
    return path, stop


FRIENDSHIP = """
    if (gPilotCase <= 7 && sCoastIndex == sStops[gPilotCase-1] + VISIT && sCoastFrames < 285)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_RIGHT;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 185)
        {
            if (field || GetLeadMonFriendship() != gPilotCase-1) gPilotResult[7] = 4;
            gPilotShot = 81;
        }
        if (sCoastFrames >= 210 && sCoastFrames % 15 == 0) gPilotKeys = B_BUTTON;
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
    out = build/'tunnel'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build, out, [[door] for door in DOORS], True)
        return
    north, visit = cross(True)
    south, checkout = cross(False)
    items = ['ITEM_ENERGY_POWDER', 'ITEM_ENERGY_ROOT', 'ITEM_HEAL_POWDER', 'ITEM_REVIVAL_HERB']
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\nextern bool32 CheckHeap(void);\nextern u8 GetLeadMonFriendship(void);\n'+driver.HOOK
    shop = driver.replace_once(SHOP, 'gPilotCase != 1 && gPilotCase != 4', 'gPilotCase > 7')
    shop = driver.replace_once(shop, 'sStops[gPilotCase-1] + 5', f'sStops[gPilotCase-1] + {checkout}')
    shop = shop.replace('DPAD_UP','DPAD_LEFT').replace('SELECTED_ITEMS', ','.join(['ITEM_NONE']*7+items*2))
    shop = shop.replace('SELECTED_ROWS', ','.join(['0']*7+list('0123')*2))
    shop = shop.replace('gPilotShot = 3','gPilotShot = 8')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = driver.replace_once(hook, anchor, shop+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, FRIENDSHIP.replace('VISIT', str(visit))+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n'+driver.SETUP
    setup = driver.replace_once(setup,'    CalculatePlayerPartyCount();\n    SetMonData', '''
    CalculatePlayerPartyCount();
    if (gPilotCase <= 7)
    {
        static const u8 levels[] = {0, 1, 50, 100, 150, 200, 255};
        SetMonData(&gPlayerParty[0], MON_DATA_FRIENDSHIP, &levels[gPilotCase-1]);
    }
    Nuzlocke_ChooseMode(gPilotCase > 11 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    SetMonData''')
    setup = setup.replace('LANGUAGE_TEST', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [north]*7 + [south]*8)
    assert len({(out/f'sea-case{i}-step80.png').read_bytes() for i in range(1,8)}) == 7
    for i in range(8,16):
        assert (out/f'sea-case{i}-step82.png').is_file(), i


if __name__ == '__main__':
    main()
