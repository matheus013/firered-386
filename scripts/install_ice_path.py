"""Extend the existing Ice Path without renumbering either exterior door."""
import argparse
import json
from pathlib import Path
import struct

from install_johto_pilot import RULES
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import behavior_names, convert_attributes, words


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode())


def install(game,hns):
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    source = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    first = data/'maps/Johto_IcePath_1F/map.json'
    base = read(first)
    ref = read(hns/'data/maps/IcePath_1F/map.json')
    assert [w['dest_map'] for w in base['warp_events'][:2]] == ['MAP_JOHTO_ROUTE44','MAP_JOHTO_BLACKTHORN_CITY']
    for index in (1,2):
        door = dict(ref['warp_events'][index],dest_map='MAP_JOHTO_ICE_PATH_B1F')
        if door not in base['warp_events']:
            base['warp_events'].append(door)
        assert base['warp_events'].index(door) == index+1
    write(first,base)
    tiles = set()
    for floor in range(1,5):
        m = read(hns/f'data/maps/IcePath_B{floor}F/map.json')
        old = source[m['layout']]
        name = 'Johto_'+m['name']
        layout = dict(old,id='LAYOUT_JOHTO_ICE_PATH_B%dF'%floor,name=name+'_Layout',
                      primary_tileset='gTileset_JohtoPilotGeneral',secondary_tileset='gTileset_JohtoPilotCaveIce',
                      border_width=2,border_height=2)
        for field in ('blockdata_filepath','border_filepath'):
            src = hns/old[field]
            layout[field] = f'data/layouts/{name}/{src.name}'
            dest = game/layout[field]
            dest.parent.mkdir(exist_ok=True,parents=True)
            raw = bytearray(src.read_bytes())
            if field == 'blockdata_filepath':
                def replace(x,y,before,after):
                    off = 2*(x+y*old['width'])
                    assert struct.unpack_from('<H',raw,off)[0] == before
                    struct.pack_into('<H',raw,off,after)
                # Replace the event-driven fall with a bidirectional ladder.
                if floor == 1:
                    replace(16,12,0x3286,0x3285)
                if floor == 2:
                    replace(16,16,0x3343,0x3296)
                    # The boulder that stops the west slide is already in place.
                    replace(8,12,0x334b,0x75c)
            dest.write_bytes(raw)
            tiles.update((v&1023)-640 for v in words(raw) if (v&1023)>=640)
        if not any(l.get('id') == layout['id'] for l in layouts['layouts']):
            layouts['layouts'].append(layout)
        room = dict(base,id='MAP_JOHTO_ICE_PATH_B%dF'%floor,name=name,layout=layout['id'],
                    floor_number=-floor,allow_escaping=False,object_events=[],coord_events=[],bg_events=[],
                    warp_events=m['warp_events'])
        for w in room['warp_events']:
            if w['dest_map'] == ref['id']:
                w['dest_warp_id'] = str(int(w['dest_warp_id'])+1)
            w['dest_map'] = w['dest_map'].replace('MAP_','MAP_JOHTO_',1)
        folder = data/'maps'/name
        register_map(groups,JOHTO_ROOMS,name)
        write(folder/'map.json',room)
        (folder/'scripts.inc').write_bytes(f'{name}_MapScripts::\n\t.byte 0\n'.encode())
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)

    # The pilot only populated attributes visible on the ground floor.
    attrs = data/'tilesets/secondary/johto_pilot_cave_ice/metatile_attributes.bin'
    out = bytearray(attrs.read_bytes())
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    original = words((hns/'data/tilesets/secondary/cave_ice/metatile_attributes.bin').read_bytes())
    rules = {key:value[0] for key,value in RULES.items()}
    # No cracking floor event in this adaptation.
    rules.update(MB_CRACKED_FLOOR=0,MB_CRACKED_FLOOR_HOLE=0,MB_SOUTHWARD_CURRENT=0x02000453)
    for i in tiles:
        word = original[i]
        behavior = word & 255
        out[i*4:i*4+4] = convert_attributes(struct.pack('<H',word),{behavior:rules[names[behavior]]})
    attrs.write_bytes(out)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
