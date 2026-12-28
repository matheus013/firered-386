"""Save on the final Blackthorn bridge, reset mGBA and cross all bridges back."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_interior_save import BOOT
from test_johto_platforms import paths
from test_victory_road import run_paths

SAVE = """
            if ((gPilotCase & 1) != 0)
            {
                SaveMapView();
                if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                    gPilotResult[7] = 12;
            }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'bridge-save'
    out.mkdir(exist_ok=True)
    walk = paths()[1]
    stop = next(i for i,s in enumerate(walk) if s[-1] == 13)
    assert 19 <= walk[stop][-2] <= 21
    visits = [walk[:stop+1], [walk[stop][1:], *walk[stop+1:]]]
    hook = '#include "fieldmap.h"\n#include "save.h"\n#include "overworld.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook,marker,SAVE+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,visits)


if __name__ == '__main__':
    main()
