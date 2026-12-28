"""Resume three cave journeys from flash and reach the next exterior on foot."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
import test_dragons_den as den
import test_ice_path as ice
import test_union_cave as union
from test_blackthorn_save import SAVE
from test_interior_save import BOOT
from test_victory_road import run_paths


def visits():
    for start, commands, room in (
        (den.START, den.plan(), den.SHRINE),
        (ice.START, ice.trip(ice.OUTWARD, ice.END), ice.B4),
        (union.START, union.route(False), union.B2),
    ):
        path = [start]+[(key, area, x, y, surf) for key, _, area, x, y, surf in commands]
        # Stop one step beyond the floor transition, on dry land.
        stop = next(i for i, step in enumerate(path[1:], 1) if step[1] == room)+1
        assert path[stop][1] == room and not path[stop][-1]
        yield path[:stop+1]
        yield [path[stop][1:4], *path[stop+1:]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'cave-save'
    out.mkdir(exist_ok=True)
    hook = '#include "fieldmap.h"\n#include "save.h"\n#include "overworld.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook,marker,SAVE+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,list(visits()))


if __name__ == '__main__':
    main()
