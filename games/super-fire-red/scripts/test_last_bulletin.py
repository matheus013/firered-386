"""Run prepared mGBA fixtures for the Slateport signal, including a native save reload."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hoenn_beacon import BOOT
from test_victory_road import run_paths

PILOT = ('MAP_HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_2F', 1, 9)
MARKET = ('MAP_HOENN_SLATEPORT_CITY', 14, 52)
MUSEUM = ('MAP_HOENN_SLATEPORT_CITY', 26, 27)
# Offer, both signs, wrong channel, win, reload, reverse order, repeated clue,
# then incomplete broadcast, incomplete transmitter, Rocket admin and Kanto.
SCENES = (PILOT, MARKET, MUSEUM, PILOT, PILOT, PILOT, MUSEUM, MARKET, MARKET,
          PILOT, PILOT, PILOT, PILOT)
TALK = """
    if (sCoastFrames == 1 && !field)
    {
        sCoastFrames = 0;
        return;
    }
    if (sCoastFrames < 1000)
    {
        if (sCoastFrames == 45)
            gPilotKeys = group == MAP_GROUP(MAP_HOENN_SLATEPORT_CITY) && map == MAP_NUM(MAP_HOENN_SLATEPORT_CITY)
                ? DPAD_UP : DPAD_LEFT;
        if (sCoastFrames == 75) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 210) gPilotShot = 20;
        if (sCoastFrames == 230)
            gPilotKeys = gPilotCase == 5 ? B_BUTTON : A_BUTTON;
        if (sCoastFrames == 390 && (gPilotCase == 1 || gPilotCase == 5)) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 550) gPilotShot = 21;
        if (!field && sCoastFrames >= 560 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
PREP = """
    {
        static const u8 initial[] = {0,1,2,4,4,0,1,3,2,0,0,0,0};
        VarSet(VAR_SLATEPORT_BULLETIN, initial[gPilotCase-1]);
        VarSet(VAR_HOENN_STORY, gPilotCase == 10 ? 18 : 19);
        VarSet(VAR_0x40FD, gPilotCase == 11 ? 2 : 3);
        if (gPilotCase != 12) FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
        if (gPilotCase != 13) FlagSet(FLAG_SYS_GAME_CLEAR);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
"""
CHECK = """
            static const u8 expected[] = {1,2,4,4,6,6,3,4,2,0,0,0,0};
            gPilotResult[8] = VarGet(VAR_SLATEPORT_BULLETIN);
            gPilotResult[9] = BagGetQuantityByItemId(ITEM_MAX_REPEL);
            if (gPilotResult[8] != expected[gPilotCase-1] ||
                gPilotResult[9] != ((gPilotCase == 5 || gPilotCase == 6) ? 2 : 0))
                gPilotResult[7] = 15;
            if (gPilotCase == 5)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 10;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled build')
    out = build / ('bulletin79pre' if args.before else 'bulletin79pt' if args.ptbr else 'bulletin79en')
    out.mkdir(exist_ok=True)
    hook = '#include "save.h"\n#include "item.h"\n#include "constants/items.h"\n#include "event_data.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    if not args.before:
        hook = driver.replace_once(hook, marker, CHECK + marker)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, marker, TALK + marker)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
        run_paths(build, out, [[start] for start in (SCENES[:2] if args.before else SCENES)])


if __name__ == '__main__':
    main()
