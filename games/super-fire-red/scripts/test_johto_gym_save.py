"""Save inside four Johto puzzles and walk out after loading the flash image."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_interior_save import BOOT
from test_johto_switches import paths
from test_goldenrod_gym import cases
from test_mahogany_ice import path
from test_blackthorn_save import SAVE
from test_victory_road import run_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'gym-save'
    out.mkdir(exist_ok=True)
    violet, cianwood = paths()
    visits = []
    for walk,point in ((violet,(11,12)), (cianwood,(10,7)),
                       (cases(False)[0],(7,7)), (path(False),(12,5))):
        stop = next(i for i,s in enumerate(walk) if s[-2:] == point)
        visits.extend([walk[:stop+1], [walk[stop][1:], *walk[stop+1:]]])
    hook = '#include "fieldmap.h"\n#include "save.h"\n#include "overworld.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook,marker,SAVE+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,visits)


if __name__ == '__main__':
    main()
