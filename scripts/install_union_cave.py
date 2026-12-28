"""Add Union Cave B1F and B2F after the Johto base maps, preserving 1F route slots."""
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
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False)+'\n').encode())


def install(game, hns):
    data = game/'data'
    maps = data/'maps'
    groups = read(maps/'map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    hall = maps/'Johto_UnionCave_1F/map.json'
    top = read(hall)
    top_slots = {}
    for index, door in enumerate(read(hns/'data/maps/UnionCave_1F/map.json')['warp_events']):
        if door['dest_map'] != 'MAP_UNION_CAVE_B1F':
            continue
        warp = dict(door,dest_map='MAP_JOHTO_UNION_CAVE_B1F')
        if warp not in top['warp_events']:
            if any((d['x'],d['y']) == (warp['x'],warp['y']) for d in top['warp_events']):
                raise ValueError('Union Cave ladder occupied')
            top['warp_events'].append(warp)
        top_slots[str(index)] = str(top['warp_events'].index(warp))
    used = set()
    for floor in (1,2):
        ref = read(hns/f'data/maps/UnionCave_B{floor}F/map.json')
        name = 'Johto_'+ref['name']
        room = dict(top, name=name,id='MAP_JOHTO_UNION_CAVE_B%dF'%floor,
                    layout='LAYOUT_JOHTO_UNION_CAVE_B%dF'%floor, floor_number=-floor,
                    object_events=[],coord_events=[],bg_events=[],warp_events=[])
        source = refs[ref['layout']]
        assert source['secondary_tileset'] == 'gTileset_Cave_Default'
        layout = dict(source,id=room['layout'],name=name+'_Layout',
                      primary_tileset='gTileset_JohtoPilotGeneral',
                      secondary_tileset='gTileset_JohtoPilotCave',border_width=2,border_height=2)
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/source[field]
            layout[field] = f'data/layouts/{name}/{path.name}'
            target = game/layout[field]
            target.parent.mkdir(parents=True,exist_ok=True)
            content = path.read_bytes()
            used.update((v & 1023)-640 for v in words(content) if (v & 1023)>=640)
            target.write_bytes(content)
        if not any(l.get('id')==layout['id'] for l in layouts['layouts']):
            layouts['layouts'].append(layout)
        for door in ref['warp_events']:
            if door['dest_map']=='MAP_RUINS_OF_ALPH_OUTSIDE':
                # Both exits require the yet-uninstalled exterior.
                continue
            slot = door['dest_warp_id']
            if door['dest_map']=='MAP_UNION_CAVE_1F':
                slot = top_slots[slot]
            room['warp_events'].append(dict(door,dest_map=door['dest_map'].replace('MAP_', 'MAP_JOHTO_',1),
                                             dest_warp_id=slot))
        folder = maps/name
        register_map(groups,JOHTO_ROOMS,name)
        write(folder/'map.json',room)
        (folder/'scripts.inc').write_bytes(f'{name}_MapScripts::\n\t.byte 0\n'.encode())
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)

    # The pilot only converted attributes for the blocks then in use.
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    attrs = words((hns/'data/tilesets/secondary/cave_default/metatile_attributes.bin').read_bytes())
    target = data/'tilesets/secondary/johto_pilot_cave/metatile_attributes.bin'
    out = bytearray(target.read_bytes())
    for i in sorted(used):
        kind = attrs[i]&255
        packed = convert_attributes(struct.pack('<H',attrs[i]), {kind:RULES[names[kind]][0]})
        if out[4*i:4*i+4] not in (bytes(4),packed):
            raise ValueError(f'Conflicting cave behavior {i}')
        out[4*i:4*i+4] = packed
    target.write_bytes(out)
    write(hall,top)
    write(maps/'map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
