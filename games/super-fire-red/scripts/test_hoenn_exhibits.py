"""Face one spot per exhibit and confirm its message opens and closes in mGBA."""
import argparse
import json
from pathlib import Path
import struct
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths


def visits():
    layouts = json.loads((driver.GAME/'data/layouts/layouts.json').read_text())['layouts']
    for path in sorted((driver.GAME/'data/maps').glob('Hoenn_*Museum*F/map.json')):
        area = json.loads(path.read_text())
        layout = next(l for l in layouts if l.get('id') == area['layout'])
        width = layout['width']
        blocks = (driver.GAME/layout['blockdata_filepath']).read_bytes()
        walkable = {(k % width, k // width) for k,(v,) in enumerate(struct.iter_unpack('<H', blocks)) if not v & 0xc00}
        walkable -= {(w['x'],w['y']) for w in area['warp_events']}
        for spot in area['bg_events']:
            for key,dx,dy in [('UP',0,-1),('RIGHT',1,0),('LEFT',-1,0),('DOWN',0,1)]:
                x,y = spot['x']-dx,spot['y']-dy
                if (x,y) in walkable:
                    yield spot['script'], [(area['id'],x,y),(key,area['id'],x,y)]
                    break


MENU = """
    if (sCoastIndex == sStops[gPilotCase - 1] + 1 && sCoastFrames <= 230)
    {
        if (sCoastFrames == 1) gPilotKeys = step->keys;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 50 && CHECK_MESSAGE) gPilotResult[7] = 4;
        if (sCoastFrames == 185) gPilotShot = 21;
        if (sCoastFrames >= 195 && sCoastFrames % 10 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'exhibits'
    out.mkdir(exist_ok=True)
    examples = {}
    for label,path in visits():
        examples.setdefault(label,path)
    assert len(examples) == 34
    paths = list(examples.values())
    (out/'labels.txt').write_text('\n'.join(examples))
    anchor = '    if (arrived && field && surf == step->surfing)'
    menu = MENU.replace('CHECK_MESSAGE', '0' if args.baseline else 'IsFieldMessageBoxHidden()')
    hook = '#include "field_message_box.h"\n' + driver.replace_once(driver.HOOK, anchor, menu + anchor)
    setup = driver.replace_once(driver.SETUP, '    WarpIntoMap();', '''
    WarpIntoMap();
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    if args.ptbr:
        setup = '#include "game_settings.h"\n' + setup.replace('    WarpIntoMap();', '    WarpIntoMap();\n    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);')
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build,out,paths,args.baseline)


if __name__ == '__main__':
    main()
