"""Walk in from town, speak to one resident, and return to the same street tile."""
import argparse
from collections import deque
import json
from pathlib import Path
import struct
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths

MOVES = {'UP':(0,-1), 'LEFT':(-1,0), 'RIGHT':(1,0), 'DOWN':(0,1)}
BACK = dict(UP='DOWN', DOWN='UP', LEFT='RIGHT', RIGHT='LEFT')


def plan(home, layout, obj):
    town = json.loads((driver.GAME/'data/maps'/home['name'].rsplit('_',1)[0]/'map.json').read_bytes())
    door, = [w for w in town['warp_events'] if w['dest_map']==home['id']]
    start = town['id'], door['x'], door['y']+1
    mat = home['warp_events'][int(door['dest_warp_id'])]
    pos = mat['x'],mat['y']
    target = obj['x'],obj['y']
    w = layout['width']
    grid = (driver.GAME/layout['blockdata_filepath']).read_bytes()
    free = {(i%w,i//w) for i,(v,) in enumerate(struct.iter_unpack('<H',grid)) if not v&0xc00}
    assert target in free, (home['name'],target)
    if home['name']=='Hoenn_FortreeCity_DecorationShop':
        target = obj['x'],obj['y']+1  # speak across the counter
    queue = deque([(pos,[])])
    seen = {pos}
    while queue:
        (x,y), path = queue.popleft()
        for key,(dx,dy) in MOVES.items():
            nxt = x+dx,y+dy
            if nxt == target:
                route = [start,('UP',home['id'],*pos),*path]
                stop = len(route)
                for i in range(stop-1,1,-1):
                    route.append((BACK[route[i][0]],*route[i-1][1:]))
                route.append(('DOWN',*start))
                return route,stop,key
            if nxt in free and nxt not in seen:
                queue.append((nxt,path+[(key,home['id'],*nxt)]))
                seen.add(nxt)
    raise ValueError(home['name'])


def routes():
    layouts = {l['id']:l for l in json.loads((driver.GAME/'data/layouts/layouts.json').read_bytes())['layouts'] if 'id' in l}
    for p in sorted((driver.GAME/'data/maps').glob('Hoenn_*/map.json')):
        h = json.loads(p.read_bytes())
        for obj in h['object_events']:
            if obj['script']==h['name']+'_EventScript_Resident':
                yield h['name'],plan(h,layouts[h['layout']],obj)


TALK = """
    {
        static const struct {u16 stop, face;} visit[] = {VISITS};
        if (sCoastIndex == sStops[gPilotCase-1] + visit[gPilotCase-1].stop && sCoastFrames <= 420)
        {
            if (sCoastFrames == 1) gPilotKeys = visit[gPilotCase-1].face;
            if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 150)
            {
                if (field) gPilotResult[7] = 4;
                gPilotShot = 81;
            }
            if (sCoastFrames == 225) gPilotShot = 82;
            if (sCoastFrames > 160 && sCoastFrames % 18 == 0) gPilotKeys = B_BUTTON;
            return;
        }
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/'residents'
    out.mkdir(exist_ok=True)
    homes = dict(routes())
    assert len(homes)==48
    (out/'names.txt').write_text('\n'.join(homes))
    paths = [r for r,_,_ in homes.values()]
    if args.baseline:
        run_paths(build,out,[p[:2] for p in paths],True)
        return
    visits = ','.join('{%d,DPAD_%s}' % (stop,key) for _,stop,key in homes.values())
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK,anchor,TALK.replace('VISITS',visits)+anchor)
    setup = '#include "game_settings.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    GameSettings_SetLanguage(LANG_ID);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('LANG_ID','GAME_LANGUAGE_PTBR' if args.ptbr else 'GAME_LANGUAGE_EN')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)


if __name__ == '__main__':
    main()
