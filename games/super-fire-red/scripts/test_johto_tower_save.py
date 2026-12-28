"""Resume both towers and an Alph writing room from flash and walk back out."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
import test_burned_tower as burned
import test_bell_tower as bell
import test_alph_chambers as alph
from test_blackthorn_save import SAVE
from test_interior_save import BOOT
from test_victory_road import run_paths


def visits():
    tower = [bell.START]+[(key, area, x, y) for key, _, area, x, y, _ in bell.plan()]
    for path, room, point in (
        (burned.path(),burned.BASE,(17,12)),
        (tower,bell.FLOORS[8],(7,5)),
        (alph.cases()[0],'MAP_JOHTO_RUINS_OF_ALPH_WORDS_ROOM4',(6,2)),
    ):
        stop = next(i for i, step in enumerate(path) if step[1:] == (room,*point))
        yield path[:stop+1]
        yield [path[stop][1:], *path[stop+1:]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'tower-save'
    out.mkdir(exist_ok=True)
    hook = '#include "fieldmap.h"\n#include "save.h"\n#include "overworld.h"\n'
    hook += driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);', BOOT)
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook,marker,SAVE+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,list(visits()))


if __name__ == '__main__':
    main()
