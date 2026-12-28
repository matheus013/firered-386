"""Attach the seven Whirl Islands layouts to the four existing Route 41 beaches."""
import argparse
from pathlib import Path
import shutil
import struct

from install_johto_gyms import read, write, tileset
from install_johto_pilot import RULES, TILESETS
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import behavior_names, convert_attributes, words

FLOORS = {'1F':1,'B1F':-1,'B1F_Inner':-1,'B2F':-2,'B3F':-3,'Descent':0,'LugiaChamber':0}


def johto(name):
    return name.replace('MAP_','MAP_JOHTO_',1)


def install(game,hns):
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    coast = data/'maps/Johto_Route41/map.json'
    route = read(coast)
    slots = {}
    for i,door in enumerate(read(hns/'data/maps/Route41/map.json')['warp_events']):
        if door['dest_map'] != 'MAP_WHIRL_ISLANDS_1F':
            continue
        entry = dict(door,dest_map=johto(door['dest_map']))
        if entry not in route['warp_events']:
            assert not any((e['x'],e['y']) == (entry['x'],entry['y']) for e in route['warp_events'])
            route['warp_events'].append(entry)
        slots[str(i)] = str(route['warp_events'].index(entry))
    assert len(slots) == 4

    used = set()
    primary,src,dst,_ = TILESETS['gTileset_Johto_NorthEast']
    for suffix,floor in FLOORS.items():
        area = read(hns/f'data/maps/WhirlIslands_{suffix}/map.json')
        name = 'Johto_'+area['name']
        original = refs[area['layout']]
        assert original['primary_tileset'] == 'gTileset_Johto_NorthEast'
        assert original['secondary_tileset'] == 'gTileset_WhirlIslands'
        assert (original['width']+15)*(original['height']+14) <= 0x2800
        spec = dict(original,id=original['id'].replace('LAYOUT_','LAYOUT_JOHTO_',1),
                    name=name+'_Layout',primary_tileset='gTileset_'+primary,
                    secondary_tileset='gTileset_JohtoWhirlIslands',border_width=2,border_height=2)
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/original[field]
            spec[field] = f'data/layouts/{name}/{path.name}'
            target = game/spec[field]
            target.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(path,target)
            used.update(i&1023 for i in words(path.read_bytes()))
        if not any(l.get('id') == spec['id'] for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        for w in area['warp_events']:
            if w['dest_map'] == 'MAP_ROUTE41':
                w['dest_warp_id'] = slots[w['dest_warp_id']]
            w['dest_map'] = johto(w['dest_map'])
        area.update(id=johto(area['id']),name=name,layout=spec['id'],music='MUS_VICTORY_ROAD',
                    region_map_section=route['region_map_section'],show_map_name=False,
                    requires_flash=False,weather='WEATHER_NONE',allow_cycling=False,allow_escaping=False,
                    battle_scene='MAP_BATTLE_SCENE_NORMAL',object_events=[],coord_events=[],bg_events=[],
                    connections=None,floor_number=floor)
        folder = data/'maps'/name
        write(folder/'map.json',area)
        (folder/'scripts.inc').write_bytes((name+'_MapScripts::\n\t.byte 0\n').encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    rules = {k:v[0] for k,v in RULES.items()}
    tileset(game,hns,'whirl_islands',{i-640 for i in used if i>=640},names,
            rules=rules,prefix='johto_',label='JohtoWhirlIslands')
    attrs = words((hns/'data/tilesets'/src/'metatile_attributes.bin').read_bytes())
    file = data/'tilesets'/dst/'metatile_attributes.bin'
    out = bytearray(file.read_bytes())
    for i in sorted(used):
        if i>=640 or out[i*4:i*4+4] != bytes(4):
            continue
        kind = attrs[i]&255
        out[i*4:i*4+4] = convert_attributes(struct.pack('<H',attrs[i]),{kind:rules[names[kind]]})
    file.write_bytes(out)
    write(coast,route)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
