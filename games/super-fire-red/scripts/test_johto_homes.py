"""Exercise Johto homes, dialogue, shelf, exit and post-gift reply via mGBA."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

TOWN = 'MAP_JOHTO_CHERRYGROVE_CITY'
ROUTE = 'MAP_JOHTO_ROUTE30'
DOORS = [(TOWN,34,14,'HOUSE1',4,9), (TOWN,42,15,'HOUSE2',4,1),
         (TOWN,50,18,'HOUSE3',5,2), (ROUTE,26,40,'HOUSE',4,9),
    ('MAP_JOHTO_VIOLET_CITY',29,48,'HOUSE1',4,9),
    ('MAP_JOHTO_VIOLET_CITY',6,33,'HOUSE2',4,1),
    ('MAP_JOHTO_AZALEA_TOWN',38,24,'HOUSE1',5,2),
    ('MAP_JOHTO_ECRUTEAK_CITY',19,41,'HOUSE1',5,2),
    ('MAP_JOHTO_ECRUTEAK_CITY',28,48,'HOUSE2',4,1),
    ('MAP_JOHTO_OLIVINE_CITY',27,25,'HOUSE1',4,1),
    ('MAP_JOHTO_OLIVINE_CITY',31,25,'HOUSE2',4,9),
    ('MAP_JOHTO_OLIVINE_CITY',19,37,'HOUSE3',5,2),
    ('MAP_JOHTO_GOLDENROD_CITY',29,14,'HOUSE1',5,2),
    ('MAP_JOHTO_GOLDENROD_CITY',48,16,'HOUSE2',4,9),
    ('MAP_JOHTO_GOLDENROD_CITY',46,29,'HOUSE3',4,1),
    ('MAP_JOHTO_MAHOGANY_TOWN',27,11,'HOUSE1',4,9),
    ('MAP_JOHTO_BLACKTHORN_CITY',21,40,'HOUSE1',4,1),
    ('MAP_JOHTO_BLACKTHORN_CITY',36,42,'HOUSE2',5,2),
    ('MAP_JOHTO_BLACKTHORN_CITY',10,50,'HOUSE3',4,9),
    ('MAP_JOHTO_CIANWOOD_CITY',11,26,'HOUSE1',5,2),
    ('MAP_JOHTO_CIANWOOD_CITY',23,40,'HOUSE2',4,1),
    ('MAP_JOHTO_CIANWOOD_CITY',24,46,'HOUSE3',4,9),
]


def visit(town,x,y,suffix,mat,shelf):
    outside = (town,x,y)
    room = town+'_'+suffix
    path = [outside]
    path.extend(('UP',room,mat,row) for row in range(8,4,-1))
    path.append(('UP',room,mat,5))
    path.append(('DOWN',room,mat,6))
    dx = 1 if shelf > mat else -1
    path.extend(('RIGHT' if dx==1 else 'LEFT',room,col,6) for col in range(mat+dx,shelf+dx,dx))
    path.extend(('UP',room,shelf,row) for row in range(5,1,-1))
    path.append(('UP',room,shelf,2))
    path.extend(('DOWN',room,shelf,row) for row in range(3,8))
    path.extend(('LEFT' if dx==1 else 'RIGHT',room,col,7) for col in range(shelf-dx,mat-dx,-dx))
    path.extend([('DOWN',room,mat,8),('DOWN',*outside)])
    return path


DIALOGUE = """
    if (sCoastFrames <= 250 && sCoastIndex > sStops[gPilotCase-1]
        && step->x == (step-1)->x && step->y == (step-1)->y)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 165)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = step->y == 5 ? 41 : 42;
        }
        if (sCoastFrames >= 175 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--ptbr',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled game copy with DEWFORD_ACTIVE unset')
    out = build/'homes'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build,out,[[door[:3]] for door in DOORS],True)
        return
    paths = [visit(*door) for door in DOORS]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK,anchor,DIALOGUE+anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    if (gPilotCase == POST_GIFT) FlagSet(FLAG_GOT_JOHTO_MYSTIC_WATER);
    WarpIntoMap();
    GameSettings_SetLanguage(LANGUAGE_TEST);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('POST_GIFT', str(len(paths)+1))
    setup = setup.replace('LANGUAGE_TEST', 'GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths+[paths[2]])
    assert (out/'sea-case3-step40.png').read_bytes() != (out/f'sea-case{len(paths)+1}-step40.png').read_bytes()


if __name__ == '__main__':
    main()
