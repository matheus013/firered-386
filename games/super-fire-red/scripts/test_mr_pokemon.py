"""Read the mailbox, visit Mr. Pokémon from Route 30 and return on foot."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

ROAD = 'MAP_JOHTO_ROUTE30'
ROOM = 'MAP_JOHTO_ROUTE30_MR_POKEMONS_HOUSE'


def visit(baseline):
    path = [(ROAD,32,5),('UP',ROAD,32,5)]
    path.extend(('RIGHT',ROAD,x,5) for x in (33,34,35))
    if baseline:
        return path + [('UP',ROAD,35,5)]
    path.extend(('UP',ROOM,5,y) for y in range(8,4,-1))
    path.append(('UP',ROOM,5,5))
    path.extend(('LEFT',ROOM,x,5) for x in range(4,1,-1))
    path.extend(('UP',ROOM,2,y) for y in range(4,1,-1))
    path.append(('UP',ROOM,2,2))
    path.extend(('DOWN',ROOM,2,y) for y in range(3,6))
    path.extend(('RIGHT',ROOM,x,5) for x in range(3,6))
    path.extend(('DOWN',ROOM,5,y) for y in range(6,9))
    path.append(('DOWN',ROAD,35,5))
    return path


DIALOGUE = """
    if (sCoastFrames <= 250 && (sCoastIndex == sStops[gPilotCase-1] + 1
                               || sCoastIndex == sStops[gPilotCase-1] + 9
                               || sCoastIndex == sStops[gPilotCase-1] + 16))
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 165)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = sCoastIndex == sStops[gPilotCase-1] + 1 ? 31 :
                         sCoastIndex == sStops[gPilotCase-1] + 9 ? 32 : 33;
        }
        if (sCoastFrames >= 175 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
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
    out = build/'visit'
    out.mkdir(exist_ok=True)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK,anchor,DIALOGUE+anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    FlagSet(FLAG_BADGE05_GET);','''
    FlagSet(FLAG_BADGE05_GET);
    {
        static const u8 friendship[] = {10, 110, 215, 255};
        SetMonData(&gPlayerParty[0], MON_DATA_FRIENDSHIP, &friendship[gPilotCase-1]);
    }
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('LANGUAGE_TEST', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,[visit(args.baseline)]*(1 if args.baseline else 4),args.baseline)
    if not args.baseline:
        images = {(out/f'sea-case{i}-step31.png').read_bytes() for i in range(1,5)}
        assert len(images) == 4, 'Expected four distinct friendship responses'


if __name__ == '__main__':
    main()
