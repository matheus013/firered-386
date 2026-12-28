"""Install two Johto gym mechanisms after install_johto_gyms.py.

Use local layout tiles and FireRed events. No persistent flags or new art.
"""
import argparse
import json
from pathlib import Path
import struct

AZALEA = 'Johto_AzaleaTown_Gym'
BLACKTHORN = 'Johto_BlackthornCity_Gym'


def trigger(x, y, script, state=0):
    return dict(type='trigger', x=x, y=y, elevation=0, var='VAR_TEMP_1',
                var_value=str(state), script=script)


def azalea(game):
    layout = (game/'data/layouts'/AZALEA/'map.bin').read_bytes()
    events = []
    lines = [AZALEA+'_MapScripts::', '\t.byte 0', '']
    # The winding rails follow the six pairs of stops in the local HNS layout.
    # Draw the next plank, glide, then restore the exact rail and collision.
    for direction in ('up','down','left','right'):
        lines += [f'AzaleaLift_{direction}:',f'\tslide_{direction}','\tstep_end','']
    lines += [r'    .macro azalea_glide x, y, direction, rail, collision',
              r'    setmetatile \x, \y, 0x2fb, 0',
              r'    special DrawWholeMapView',
              r'    applymovement OBJ_EVENT_ID_PLAYER, AzaleaLift_\direction',
              r'    waitmovement 0',
              r'    setmetatile \x, \y, \rail, \collision',
              r'    .endm','']
    for y, destinations in ((39,(11,16,6)),(23,(6,16,11))):
        for x, dest in zip((6,11,16), destinations):
            rail = [(x,y-i) for i in range(7)]
            dx = 1 if dest > x else -1
            rail.extend((i,y-6) for i in range(x+dx,dest+dx,dx))
            rail.extend((dest,y-i) for i in range(7,13))
            for route in (rail, rail[::-1]):
                label = 'AzaleaLift_%d_%d' % route[0]
                events.append(trigger(*route[0],label))
                lines += [label+'::','\tlockall','\tplayse SE_LEDGE']
                for (a,b),(u,v) in zip(route,route[1:]):
                    tile, = struct.unpack_from('<H',layout,2*(v*24+u))
                    direction = {(0,-1):'up',(0,1):'down',(-1,0):'left',(1,0):'right'}[u-a,v-b]
                    lines.append(f'\tazalea_glide {u}, {v}, {direction}, {tile & 1023:#x}, {int(bool(tile&3072))}')
                lines += ['\tspecial DrawWholeMapView','\treleaseall','\tend','']
    return events, lines+['\t.purgem azalea_glide']


def blackthorn():
    # Opening order follows the four sets of floor switches. Keep the bridge
    # under the player on map reload, including after saving on a span.
    events = []
    lines = [BLACKTHORN+'_MapScripts::','\tmap_script MAP_SCRIPT_ON_LOAD, BlackthornLift_Load',
             '\t.byte 0','','BlackthornLift_Load::']
    for i in range(1,5):
        lines.append(f'\tcall_if_ge VAR_TEMP_1, {i}, BlackthornLift_Restore{i}')
    lines += ['\tend','']
    for i,(x,y) in enumerate(((19,55),(17,41),(25,26),(19,16)),1):
        label = f'BlackthornLift_Deploy{i}'
        for j in range(3):
            events.append(trigger(x+(j if i!=3 else 0),y+(j if i==3 else 0),label,i-1))
        if i==3:
            slices = [[(u,26,0x359),(u,27,0x35a),(u,28,0x35a),(u,29,0x361)]
                      for u in range(23,16,-1)]
        else:
            end = {1:47,2:35,4:11}[i]
            slices = [[(u,v,0x35a) for u in range(x,x+3)] for v in range(y-1,end-1,-1)]
            if i==2:
                slices += [[(u,32,0x359),(u,33,0x35a),(u,34,0x35a),(u,35,0x361)]
                           for u in range(20,23)]
        labels = [f'BlackthornLift_{i}_{j}' for j in range(len(slices))]
        lines += [label+'::','\tlockall','\tplayse SE_BANG']
        for part in labels:
            lines += ['\tcall '+part,'\tspecial DrawWholeMapView','\tdelay 5']
        lines += [f'\tsetvar VAR_TEMP_1, {i}','\treleaseall','\tend','',
                  f'BlackthornLift_Restore{i}::']
        lines += ['\tcall '+part for part in labels]+['\treturn','']
        for part, row in zip(labels,slices):
            lines.append(part+'::')
            for u,v,tile in row:
                lines.append(f'\tsetmetatile {u}, {v}, {tile:#x}, {int(tile==0x361)}')
            lines += ['\treturn','']
    return events,lines


def install(game):
    for name, (events,lines) in ((AZALEA,azalea(game)),(BLACKTHORN,blackthorn())):
        folder = game/'data/maps'/name
        header = folder/'map.json'
        area = json.loads(header.read_bytes())
        area['coord_events'] = events
        header.write_bytes((json.dumps(area,indent=2,ensure_ascii=False)+'\n').encode())
        (folder/'scripts.inc').write_bytes(('\n'.join(lines).rstrip()+'\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    install(parser.parse_args().game)
