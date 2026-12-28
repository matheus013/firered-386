"""Walk from Route 48 around all six Johto Safari habitats and return."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases

START = ('MAP_JOHTO_ROUTE48',22,0)
DIR = {'U':('UP',0,-1), 'L':('LEFT',-1,0), 'D':('DOWN',0,1), 'R':('RIGHT',1,0)}


def route():
    steps = [('', 'POS', *START, 0)]

    def cross(key, target, x, y):
        steps.append((key, 'MAP', 'MAP_JOHTO_SAFARI_ZONE_' + target, x, y, 0))

    def walk(sequence):
        _, _, area, x, y, _ = steps[-1]
        for leg in sequence.split():
            key, dx, dy = DIR[leg[0]]
            for _ in range(int(leg[1:])):
                x, y = x+dx, y+dy
                steps.append((key, 'POS', area, x, y, 0))

    hall = 'GATE_SAFARI_ZONE_ENTRANCE'
    cross('UP','GATE',15,30)
    walk('R1 U21')
    cross('UP',hall,9,13)
    walk('U11')
    cross('UP','ENTERANCE',14,9)
    walk('U9')
    cross('UP','LOW_MID',18,29)
    walk('L1 U1 L2 U6 L2 U6 L3 U4 L3 D2 L7')
    cross('LEFT','LOW_LEFT',35,14)
    walk('L4 U2 L2 U9 L3 D2 L3 U5')
    cross('UP','TOP_LEFT',17,29)
    walk('L2 U3 L1 U2 L4 U2 L2 U11 R1 U3 R1 U1 R10 D3 R3 D5 R6')
    cross('RIGHT','TOP_MID',0,15)
    walk('R8 U2 R8 D2 R8 U4 R5 D2 R1 D1 R7')
    cross('RIGHT','TOP_RIGHT',0,14)
    walk('R18 D3 L3 D14')
    cross('DOWN','LOW_RIGHT',15,0)
    walk('D13 L3 U2 L3 D1 L1 D1 L1 D1 L1 D1 L3 D5 L3')
    cross('LEFT','LOW_MID',37,14)
    walk('L8 U2 L3 D11 L5 D4 L2 D2')
    cross('DOWN','ENTERANCE',15,0)
    walk('L1 D9')
    cross('DOWN',hall,9,2)
    walk('D11')
    cross('DOWN','GATE',16,9)
    walk('D21 L1')
    steps.append(('DOWN','MAP',*START,0))
    return steps[1:]


# Compare the resource counters at every map boundary. Only active habitats
# may hold balls and steps, and revisiting Low Mid must not refill them.
COUNTERS = """
        if (step->shot)
        {
            u8 off = 8 + (step->shot - 1) * 4;
            gPilotResult[off] = GetSafariZoneFlag();
            gPilotResult[off + 1] = gNumSafariBalls;
            gPilotResult[off + 2] = gSafariZoneStepCounter;
            gPilotResult[off + 3] = gSafariZoneStepCounter >> 8;
        }
"""


def check_counters(row, shots, steps):
    previous = 601
    for i, index in enumerate(shots):
        area = steps[index-1][2] if index else START[0]
        active = area.startswith(('MAP_JOHTO_SAFARI_ZONE_LOW_', 'MAP_JOHTO_SAFARI_ZONE_TOP_'))
        off = 8 + i * 4
        flag, balls = row[off:off+2]
        remaining = int.from_bytes(row[off+2:off+4], 'little')
        if active:
            assert flag and balls == 30 and 0 < remaining < previous, (area, flag, balls, remaining)
            previous = remaining
        else:
            assert not (flag or balls or remaining), (area, flag, balls, remaining)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').is_file() or driver.ACTIVE:
        parser.error('Use a disposable compiled build with DEWFORD_ACTIVE unset')
    out = build/'safari56'
    out.mkdir(exist_ok=True)
    steps = route()
    anchor = '        if (++sCoastIdle < 30) return;'
    hook = '#include "safari_zone.h"\n' + driver.replace_once(driver.HOOK, anchor, anchor + COUNTERS)
    with patch.object(driver, 'HOOK', hook):
        shots = driver.instrument(build, steps, START)
    assert 8 + 4 * len(shots) <= 128
    run_cases(build,out,1)
    match = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    if not match:
        raise RuntimeError('Missing mGBA result')
    row = bytes.fromhex(match[1])
    done = int.from_bytes(row[:2],'little')
    if row[7] or done != len(steps)+1 or list(row[4:7]) != [22,0,0]:
        raise RuntimeError((done, list(row[2:8]), steps[max(0,done-2):done+1]))
    check_counters(row, shots, steps)
    for i in range(len(shots)):
        assert (out/f'sea-case1-step{i}.png').stat().st_size
    print('PASS Johto Safari Zone round trip',len(steps),'commands',len(shots),'captures')


if __name__ == '__main__':
    main()
