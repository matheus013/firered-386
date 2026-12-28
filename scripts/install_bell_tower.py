"""Connect the sage's annex, Bellchime Trail and Tin Tower without changing older warp slots."""
import argparse
from pathlib import Path
from collections import defaultdict
import struct

from install_johto_gyms import read, write, tileset
from install_johto_pilot import RULES, TILESETS
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import behavior_names, words, convert_attributes

ANNEX = 'Johto_EcruteakCity_SageOffice2'
ROOMS = ['BellchimeTrail'] + [f'TinTower_{n}F' for n in range(1,10)] + ['TinTower_RoofDay']
TOWER = 'power_plant_generator_room'
TRAIL = 'bellchime_trail'


def install(game, hns):
    data = game/'data'
    maps = data/'maps'
    groups = read(maps/'map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    annex = read(maps/ANNEX/'map.json')
    door = dict(x=7,y=1,elevation=0,dest_map='MAP_JOHTO_BELLCHIME_TRAIL',dest_warp_id='0')
    if door not in annex['warp_events']:
        assert not any((w['x'],w['y']) == (7,1) for w in annex['warp_events'])
        annex['warp_events'].append(door)
    slot = str(annex['warp_events'].index(door))
    write(maps/ANNEX/'map.json',annex)
    file = maps/ANNEX/'scripts.inc'
    text = file.read_text(encoding='utf8')
    if 'BellchimeDoor' not in text:
        marker = ANNEX+'_MapScripts::\n'
        assert marker in text
        file.write_bytes(text.replace(marker+'\t.byte 0',marker+
            '\tmap_script MAP_SCRIPT_ON_LOAD, BellchimeDoor\n\t.byte 0\n\nBellchimeDoor::\n'
            '\tsetmetatile 7, 1, 0x60, FALSE\n\tend').encode())
    used = defaultdict(set)
    labels = {TRAIL:'JohtoBellchime', TOWER:'JohtoTinTower'}
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    rules = {k:v[0] for k,v in RULES.items()}
    rules.update(MB_INDOOR_ENCOUNTER=0, MB_DOWN_RIGHT_STAIR_WARP=0, MB_AQUA_HIDEOUT_WARP=0x61,
                 MB_UNUSED_9F=0)
    for index, room in enumerate(ROOMS):
        area = read(hns/f'data/maps/{room}/map.json')
        name = 'Johto_'+room
        layout = refs[area['layout']]
        key = TRAIL if index == 0 else TOWER
        primary, src, dst, _ = TILESETS[layout['primary_tileset']]
        spec = dict(layout,id='LAYOUT_JOHTO_'+layout['id'][7:],name=name+'_Layout',
                    primary_tileset='gTileset_'+primary,secondary_tileset='gTileset_'+labels[key],
                    border_width=2,border_height=2)
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/layout[field]
            spec[field] = f'data/layouts/{name}/{path.name}'
            dest = game/spec[field]
            dest.parent.mkdir(exist_ok=True,parents=True)
            raw = path.read_bytes()
            dest.write_bytes(raw)
            for v in words(raw):
                i = v & 1023
                if i >= 640:
                    used[key].add(i-640)
                else:
                    used[(src,dst)].add(i)
        if not any(l.get('id') == spec['id'] for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        doors = []
        for w in area['warp_events']:
            # Slot four on 8F lies outside the map at x=-1. Compress only the new slots.
            if index == 8 and w['x'] == -1:
                continue
            if w['dest_map'] == 'MAP_TIN_TOWER_8F' and int(w['dest_warp_id']) >= 5:
                w['dest_warp_id'] = str(int(w['dest_warp_id'])-1)
            if w['dest_map'] == 'MAP_ECRUTEAK_CITY_SAGE_OFFICE2':
                w.update(dest_map=annex['id'],dest_warp_id=slot)
            else:
                w['dest_map'] = 'MAP_JOHTO_'+w['dest_map'][4:]
            doors.append(w)
        area.update(id='MAP_JOHTO_'+area['id'][4:],name=name,layout=spec['id'],music='MUS_LAVENDER',
                    region_map_section=annex['region_map_section'],show_map_name=False,
                    requires_flash=False,weather='WEATHER_NONE',allow_cycling=False,allow_escaping=False,
                    battle_scene='MAP_BATTLE_SCENE_NORMAL',object_events=[],coord_events=[],bg_events=[],
                    warp_events=doors,connections=None,floor_number=index)
        folder = maps/name
        write(folder/'map.json',area)
        (folder/'scripts.inc').write_bytes((name+'_MapScripts::\n\t.byte 0\n').encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    for key, ids in used.items():
        if key in labels:
            tileset(game,hns,key,ids,names,rules=rules,prefix='johto_',label=labels[key])
            continue
        src,dst = key
        source = words((hns/'data/tilesets'/src/'metatile_attributes.bin').read_bytes())
        file = data/'tilesets'/dst/'metatile_attributes.bin'
        out = bytearray(file.read_bytes())
        for i in ids:
            code = source[i] & 255
            if names[code] not in ('MB_JUMP_EAST','MB_JUMP_WEST','MB_JUMP_SOUTH','MB_POND_WATER'):
                continue
            packed = convert_attributes(struct.pack('<H',source[i]),{code:rules[names[code]]})
            assert out[i*4:i*4+4] in (bytes(4),packed)
            out[i*4:i*4+4] = packed
        file.write_bytes(out)
    write(maps/'map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
