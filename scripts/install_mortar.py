"""Extend Mt. Mortar with both missing floors without shifting the 1F warp slots."""
import argparse
from collections import defaultdict
from pathlib import Path
import struct

from install_johto_gyms import read, write
from install_johto_pilot import RULES, TILESETS
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import behavior_names, convert_attributes, words


def install(game, hns):
    data = game/'data'
    maps = data/'maps'
    groups = read(maps/'map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    slots = {}
    for side in ('North','South'):
        path = maps/f'Johto_MtMortar_1F_{side}/map.json'
        room = read(path)
        source = read(hns/f'data/maps/MtMortar_1F_{side}/map.json')
        for i,door in enumerate(source['warp_events']):
            if door['dest_map'] not in ('MAP_MT_MORTAR_2F','MAP_MT_MORTAR_B1F'):
                continue
            entry = dict(door,dest_map=door['dest_map'].replace('MAP_','MAP_JOHTO_',1))
            if entry not in room['warp_events']:
                if any((w['x'],w['y']) == (door['x'],door['y']) for w in room['warp_events']):
                    raise ValueError(f'Occupied Mt. Mortar {side} door')
                room['warp_events'].append(entry)
            slots[source['id'],str(i)] = str(room['warp_events'].index(entry))
        write(path,room)
    used = defaultdict(set)
    for floor,number in [('2F',2),('B1F',-1)]:
        ref = read(hns/f'data/maps/MtMortar_{floor}/map.json')
        name = 'Johto_'+ref['name']
        area = dict(room,name=name,id='MAP_JOHTO_MT_MORTAR_'+floor,
                    layout='LAYOUT_JOHTO_MT_MORTAR_'+floor,floor_number=number,
                    object_events=[],coord_events=[],bg_events=[],warp_events=[])
        src = refs[ref['layout']]
        primary = TILESETS[src['primary_tileset']]
        secondary = TILESETS[src['secondary_tileset']]
        layout = dict(src,id=area['layout'],name=name+'_Layout',border_width=2,border_height=2,
                      primary_tileset='gTileset_'+primary[0],secondary_tileset='gTileset_'+secondary[0])
        for field in ('blockdata_filepath','border_filepath'):
            source = hns/src[field]
            layout[field] = f'data/layouts/{name}/{source.name}'
            dest = game/layout[field]
            dest.parent.mkdir(exist_ok=True,parents=True)
            raw = source.read_bytes()
            dest.write_bytes(raw)
            for v in words(raw):
                tile = v & 1023
                used[primary if tile < 640 else secondary].add(tile % 640)
        if not any(l.get('id')==layout['id'] for l in layouts['layouts']):
            layouts['layouts'].append(layout)
        for door in ref['warp_events']:
            slot = slots[door['dest_map'],door['dest_warp_id']]
            area['warp_events'].append(dict(door,dest_map=door['dest_map'].replace('MAP_','MAP_JOHTO_',1),
                                            dest_warp_id=slot))
        folder = maps/name
        register_map(groups,JOHTO_ROOMS,name)
        write(folder/'map.json',area)
        (folder/'scripts.inc').write_bytes(f'{name}_MapScripts::\n\t.byte 0\n'.encode())
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)

    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    for (_,src,dst,_),ids in used.items():
        attrs = words((hns/'data/tilesets'/src/'metatile_attributes.bin').read_bytes())
        target = data/'tilesets'/dst/'metatile_attributes.bin'
        out = bytearray(target.read_bytes())
        for i in sorted(ids):
            kind = attrs[i]&255
            packed = convert_attributes(struct.pack('<H',attrs[i]), {kind:RULES[names[kind]][0]})
            if out[4*i:4*i+4] not in (bytes(4),packed):
                raise ValueError(f'Conflicting {dst} attribute {i}')
            out[4*i:4*i+4] = packed
        target.write_bytes(out)
    write(maps/'map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
