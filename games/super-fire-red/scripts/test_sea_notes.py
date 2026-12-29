"""Read every optional distress-call record from the south, with no quest state writes."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_hideout_logs import INPUT
from test_victory_road import run_paths


def readings():
    for p in sorted((driver.GAME / 'data/maps').glob('Hoenn_*/map.json')):
        area = json.loads(p.read_bytes())
        for obj in area['object_events']:
            if not obj.get('script', '').startswith('SeaNote_'):
                continue
            start = (area['id'], obj['x'], obj['y'] + 1)
            yield [start, ('UP', *start)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--before', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    paths = list(readings())
    assert len(paths) == 21
    out = build / ('records-before' if args.before else 'records-pt' if args.ptbr else 'records')
    out.mkdir(exist_ok=True)
    if args.before:
        run_paths(build, out, [[p[0]] for p in paths], baseline=True)
    else:
        anchor = '    if (arrived && field && surf == step->surfing)'
        hook = '#include "event_data.h"\n' + driver.replace_once(driver.HOOK, anchor, INPUT + anchor)
        anchor = '            gPilotResult[0] = sCoastIndex;'
        check = '            if (VarGet(VAR_0x40CC) != 2) gPilotResult[7] = 9;\n'
        hook = driver.replace_once(hook, anchor, check + anchor)
        setup = '#include "game_settings.h"\n' + driver.SETUP
        config = '    VarSet(VAR_0x40CC, 2);\n'
        config += '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
        if args.ptbr:
            config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
        setup = driver.replace_once(setup, '    WarpIntoMap();', '    WarpIntoMap();\n' + config)
        with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
            run_paths(build, out, paths)
