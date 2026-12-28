"""Save in three new interiors, reset mGBA, resume from flash and walk out."""
from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_devon_services import KEYS, STATS, tour
from test_hoenn_mart_purchase import PURCHASE
from test_lilycove_shops import trip
from test_mr_pokemon import ROAD, ROOM
from test_victory_road import run_paths


def split_visit(path, stop):
    # Save after the interaction, before taking a step away from the counter.
    room = path[stop - 1][1:]
    return [path[:stop] + [('UP', *room)], [room, *path[stop:]]]


def visits():
    devon, stops = tour()
    shop, counter = trip(5, 7)
    house = [(ROAD,35,5), *(('UP',ROOM,5,y) for y in range(8,4,-1)),
             *(('DOWN',ROOM,5,y) for y in range(6,9)), ('DOWN',ROAD,35,5)]
    return [*split_visit(devon, stops[-1]), *split_visit(shop, counter),
            *split_visit(house, 5)]


BOOT = """
    if (!(gPilotCase & 1))
    {
        if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK)
        {
            gPilotResult[7] = 8;
            gPilotStage = 3;
            return;
        }
        SetMainCallback2(CB2_ContinueSavedGame);
    }
    else
        SetMainCallback2(CB2_NewGame);
"""

CHECK = """
            bool8 loaded = !(gPilotCase & 1);
            u8 place = ((gPilotCase - 1) % 6) / 2;
            if (Nuzlocke_IsHardcore() != (gPilotCase > 6)
                || GameSettings_GetLanguage() != GAME_LANGUAGE_PTBR)
                gPilotResult[7] = 9;
            if (GetMonData(gPlayerParty, MON_DATA_EFFORT_RIBBON) != (place == 0)
                || GetGameStat(GAME_STAT_RECEIVED_RIBBONS) != (place == 0))
                gPilotResult[7] = 10;
            if (BagGetQuantityByItemId(ITEM_ORANGE_MAIL) != (place == 1)
                || GetMoney(&gSaveBlock1Ptr->money) != (place == 1 ? 9950 : 10000))
                gPilotResult[7] = 11;
            if (!loaded)
                SaveMapView();
            if (!loaded && TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                gPilotResult[7] = 12;
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/'interior-save'
    out.mkdir(exist_ok=True)
    includes = ('#include "game_settings.h"\n#include "money.h"\n#include "item.h"\n'
                '#include "constants/items.h"\n#include "nuzlocke.h"\n')
    hook = includes + '#include "fieldmap.h"\n#include "save.h"\n#include "overworld.h"\nextern bool32 CheckHeap(void);\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    hook = driver.replace_once(hook, '            gPilotResult[0] = sCoastIndex;',
                               CHECK+'            gPilotResult[0] = sCoastIndex;')
    # Poll through the buy menu, then exercise the Devon staff script separately.
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    purchase = PURCHASE.replace('sCoastIndex == sStops[gPilotCase - 1] + 6',
                                'gPilotCase % 6 == 3 && sCoastIndex == sStops[gPilotCase] - 1')
    purchase = purchase.replace('ITEM_ULTRA_BALL','ITEM_ORANGE_MAIL').replace('DPAD_LEFT','DPAD_UP')
    hook = driver.replace_once(hook, anchor, purchase+anchor)
    award = KEYS.replace('sCoastIndex == sStops[gPilotCase - 1] + 1',
                         'gPilotCase % 6 == 1 && sCoastIndex == sStops[gPilotCase] - 1')
    award = award.replace('NO_STAFF', 'FALSE').replace('AWARD', '1')
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, award+anchor)
    setup = includes + 'extern volatile u32 gPilotCase;\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase > 6 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    stats = STATS.replace('SET_CASES','case 1: case 7: evs = 510; friendship = 220; break;')
    setup = setup.replace('    CalculatePlayerPartyCount();','    CalculatePlayerPartyCount();'+stats,1)
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,visits()*2)


if __name__ == '__main__':
    main()
