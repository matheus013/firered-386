"""Cross the first extended Johto group in both directions and talk to the sage."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_goldenrod_store import walk
from test_victory_road import run_paths


def visit():
    street = ('MAP_JOHTO_ECRUTEAK_CITY',39,23)
    office = street[0]+'_SAGE_OFFICE_'
    path = [street,('UP',office+'1',4,7)]
    walk(path,'LLLUUUUU')
    path.append(('UP',office+'2',4,7))
    walk(path,'UU')
    stop = len(path)
    walk(path,'DD')
    path.append(('DOWN',office+'1',1,2))
    walk(path,'DDDDDRRR')
    path.append(('DOWN',*street))
    return path,stop


TALK = """
    if (sCoastIndex == sStops[gPilotCase-1] + STOP && sCoastFrames < 440)
    {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25 || sCoastFrames == 200) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 160)
        {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 81;
        }
        if (sCoastFrames == 330) gPilotShot = 82;
        if (sCoastFrames > 340 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build without DEWFORD_ACTIVE')
    out = build/'sage44'
    out.mkdir(exist_ok=True)
    path,stop = visit()
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK,anchor,TALK.replace('STOP',str(stop))+anchor)
    setup = '#include "game_settings.h"\nextern volatile u32 gPilotCase;\n'+driver.SETUP
    setup = setup.replace('    CalculatePlayerPartyCount();','''
    CalculatePlayerPartyCount();
    {
        u8 friendship = gPilotCase % 2 == 0 ? 255 : 70;
        SetMonData(gPlayerParty, MON_DATA_FRIENDSHIP, &friendship);
        GameSettings_SetLanguage(gPilotCase <= 2 ? GAME_LANGUAGE_PTBR : GAME_LANGUAGE_EN);
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }''',1)
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,[path]*4)
    assert len({(out/f'sea-case{i}-step80.png').read_bytes() for i in range(1,5)}) == 4
