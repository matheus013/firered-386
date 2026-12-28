"""Resume a synthetic pre-expansion Goldenrod Mart save, exit and visit 2F."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import test_dewford_journey as driver
import test_victory_road as routes
from test_goldenrod_store import trip

SAVE = """
    void *bytes = NULL;
    size_t length = core->savedataClone(core, &bytes);
    assert(bytes && length == 131072);
    FILE *output = fopen("FLASH", "wb");
    assert(output && fwrite(bytes, 1, length, output) == length);
    fclose(output);
    free(bytes);
"""
RESTORE = """
    FILE *input = fopen("FLASH", "rb");
    void *bytes = malloc(131072);
    assert(input && bytes && fread(bytes, 1, 131072, input) == 131072);
    fclose(input);
    assert(core->savedataRestore(core, bytes, 131072, false));
    free(bytes);
"""


def compare(build, temp, legacy):
    # Only synthetic bytes cross the two disposable emulators. Never open a user save.
    scripts = driver.GAME/'scripts'
    sandbox = temp/'scripts'
    sandbox.mkdir(exist_ok=True)
    source = (scripts/'region_pilot_smoke.c').read_text()
    source = source.replace('"hardcore_smoke.c"',f'"{scripts}/hardcore_smoke.c"')
    if legacy:
        anchor = '    core->deinit(core);'
        source = driver.replace_once(source,anchor,SAVE+anchor)
    else:
        anchor = '        core->reset(core);'
        source = driver.replace_once(source,anchor,RESTORE+anchor)
    (sandbox/'region_pilot_smoke.c').write_text(source.replace('FLASH',str(temp/'fixture.sav')))
    run = routes.run_cases

    def run_fixture(*args):
        with patch.object(driver,'GAME',temp):
            run(*args)

    hook = '#include "save.h"\n#include "fieldmap.h"\n#include "overworld.h"\n'+driver.HOOK
    lobby, stop = trip(1)
    if legacy:
        path = lobby[:stop]
        anchor = '            gPilotResult[0] = sCoastIndex;'
        hook = driver.replace_once(hook,anchor,'''
            SaveMapView();
            if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                gPilotResult[7] = 4;
''' + anchor)
    else:
        path = [lobby[stop-1][1:], *lobby[stop:], *trip(2)[0][1:]]
        hook = driver.replace_once(hook,'    SetMainCallback2(CB2_NewGame);','''
    if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK)
    {
        gPilotResult[7] = 5;
        gPilotStage = 3;
        return;
    }
    SetMainCallback2(CB2_ContinueSavedGame);''')
    out = build/'legacy-shop'
    out.mkdir(exist_ok=True)
    with patch.object(driver,'HOOK',hook), patch.object(routes,'run_cases',run_fixture):
        routes.run_paths(build,out,[path],baseline=legacy)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('legacy',type=Path,help='pristine disposable build with the original one-floor Mart')
    parser.add_argument('current',type=Path,help='disposable build with the new department store')
    args = parser.parse_args()
    builds = [args.legacy.resolve(),args.current.resolve()]
    if driver.ACTIVE or len(set(builds)) != 2 or any(
            b == driver.GAME or not (b/'pokefirered.elf').is_file() for b in builds):
        parser.error('Use two distinct disposable builds with DEWFORD_ACTIVE unset')
    mart = 'data/maps/Johto_GoldenrodCity_Mart/map.json'
    old, new = [json.loads((b/mart).read_bytes()) for b in builds]
    if old['layout'] != 'LAYOUT_MART' or new['layout'] != 'LAYOUT_JOHTO_GOLDENROD_CITY_MART':
        parser.error('Expected the old one-floor Mart and the new five-floor store')
    with TemporaryDirectory() as tmp:
        for index, build in enumerate(builds):
            compare(build,Path(tmp),index==0)
