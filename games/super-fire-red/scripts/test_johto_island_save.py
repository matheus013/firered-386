"""Resume from the Well, Mt Mortar and open water on Route 41 after a reset."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
import test_slowpoke_well as well
import test_mortar as mortar
import test_whirl as whirl
from test_blackthorn_save import SAVE
from test_interior_save import BOOT
from test_victory_road import run_paths


def visits():
    for start, commands, checkpoint in (
        (well.START, well.route(), (well.B2,13,9,0)),
        (mortar.START, mortar.plan(), (mortar.UPPER,7,10,0)),
        (whirl.START, whirl.plan(), (whirl.SEA,34,56,1)),
    ):
        path = [start]+[(key, area, x, y, surf) for key, _, area, x, y, surf in commands]
        stop = next(i for i, step in enumerate(path) if step[1:] == checkpoint)
        yield path[:stop+1]
        yield [checkpoint, *path[stop+1:]]


def run_save_test(description, folder, paths, save=SAVE):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/folder
    out.mkdir(exist_ok=True)
    hook = '#include "constants/layouts.h"\n#include "fieldmap.h"\n#include "save.h"\n#include "overworld.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook,marker,save+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,list(paths))


if __name__ == '__main__':
    run_save_test(__doc__, 'island-save', visits())
