"""Walk from Route 42 up Mt. Mortar's falls with HM07 and return by the same entrance."""
from pathlib import Path
import argparse
import re

import test_dewford_journey as driver
from test_mortar import START, SOUTH, UPPER, plan
from test_sea_routes import run_cases


def trip():
    path = plan()
    start = path.index(('DOWN','MAP',SOUTH,30,24,0))
    descent = path[start:]
    reverse = {'UP':'DOWN','DOWN':'UP','LEFT':'RIGHT','RIGHT':'LEFT'}
    steps = []
    for cur,prev in zip(descent[:0:-1],descent[-2::-1]):
        key = reverse[cur[0]]
        if cur[1]=='MAP' and cur[-1]:
            key = 'A'
        steps.append((key,'MAP' if key=='A' or cur[2]!=prev[2] else 'POS',*prev[2:]))
    steps += [('UP','MAP',UPPER,17,37,0),('UP','POS',UPPER,17,36,0),
              ('DOWN','POS',UPPER,17,37,0)]
    return steps+descent


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'mortar-falls'
    out.mkdir(exist_ok=True)
    steps = trip()
    shots = driver.instrument(build,steps,START)
    main = build/'src/main.c'
    source = driver.replace_once(main.read_text(),'DPAD_A,','A_BUTTON,')
    main.write_text(driver.replace_once(source,'if (step->surfing && !surf)',"""if (step->keys == A_BUTTON && !arrived)
        gPilotKeys = (sCoastFrames % 16 == 1 ? A_BUTTON : 0);
    else if (step->surfing && !surf)"""))
    world = build/'src/overworld.c'
    marker = '    FlagSet(FLAG_BADGE05_GET);'
    setup = """
    FlagSet(FLAG_BADGE07_GET);
    AddBagItem(ITEM_HM07, 1);
"""
    world.write_text('#include "global.h"\n#include "item.h"\n'+driver.replace_once(
        world.read_text(),marker,marker+setup))
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Emulator did not finish')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [40,12,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    print('PASS Mt Mortar HM07',len(steps),'commands',len(shots),'captures')
