"""Walk Route 28 to both side rooms of Mt. Silver using Surf and Waterfall."""
from pathlib import Path
import argparse
import re

import test_dewford_journey as driver
from test_silver import DIR, START, OUT, LOWER, plan
from test_sea_routes import run_cases

BASIN = 'MAP_JOHTO_MT_SILVER_BASIN'
ALCOVE = 'MAP_JOHTO_MT_SILVER_ALCOVE'


def trip():
    summit = plan()
    steps = summit[:summit.index(('UP','MAP',LOWER,43,46,0))+1]

    def walk(commands):
        _,_,room,x,y,_ = steps[-1]
        # Lowercase legs are on water. Uppercase legs are on foot.
        for leg in commands.split():
            key = leg[0].upper()
            surf = int(leg[0].islower())
            for _ in range(int(leg[1:])):
                x += (key=='R')-(key=='L')
                y += (key=='D')-(key=='U')
                mode = 'SURF' if surf and not steps[-1][-1] else 'POS'
                steps.append((DIR[key],mode,room,x,y,surf))

    def capture(room, x, y):
        # MAP tells the driver to record an image even without a transition.
        assert steps[-1][2:] == (room, x, y, 0)
        steps[-1] = (steps[-1][0], 'MAP', room, x, y, 0)

    walk('U4 L8 l4 u2')
    steps.append(('A','MAP',LOWER,31,37,1))
    walk('u2 U3')
    steps.append(('UP','MAP',ALCOVE,10,10,0))
    walk('U4')
    capture(ALCOVE, 10, 6)
    walk('D4')
    steps.append(('DOWN','MAP',LOWER,31,32,0))
    walk('D2 d2 l11 u6 l6 u1 U9 u2')
    steps.append(('A','MAP',LOWER,14,14,1))
    walk('u5 l1 U4')
    steps.append(('UP','MAP',BASIN,17,32,0))
    walk('R14 U25 L14 D14')
    capture(BASIN, 17, 21)
    walk('U14 R14 D25 L14')
    steps.append(('DOWN','MAP',LOWER,13,5,0))
    walk('D3 d6')
    steps.append(('DOWN','MAP',LOWER,13,18,1))
    walk('d1 D1 R1 D8 d1 r6 d6 r11 d1')
    steps.append(('DOWN','MAP',LOWER,31,40,1))
    walk('d2 r3 R9 D4')
    return steps + summit[summit.index(('DOWN','MAP',OUT,17,8,0)):]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'silver-rooms'
    out.mkdir(exist_ok=True)
    steps = trip()
    shots = driver.instrument(build,steps,START)
    main = build/'src/main.c'
    source = main.read_text().replace('DPAD_A,','A_BUTTON,')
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
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [1,10,0]:
        raise RuntimeError((done,list(row[2:7]),steps[max(0,done-2):done+1]))
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Mt Silver side rooms',len(steps),'commands',len(shots),'captures')
