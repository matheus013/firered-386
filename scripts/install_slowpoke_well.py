"""Open both Slowpoke Well levels without changing existing Azalea door slots."""
import argparse
from collections import defaultdict
from pathlib import Path
import struct

from install_johto_pilot import RULES, TILESETS
from install_union_cave import read, write
from region_groups import register_map, JOHTO_ROOMS
from region_tilesets import behavior_names, convert_attributes, words


def fill_unused(game, hns, usage):
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    for symbol, used in usage.items():
        _, src, dest, _ = TILESETS[symbol]
        attrs = words((hns/'data/tilesets'/src/'metatile_attributes.bin').read_bytes())
        file = game/'data/tilesets'/dest/'metatile_attributes.bin'
        result = bytearray(file.read_bytes())
        for index in used:
            value = attrs[index]
            kind = value & 255
            converted = convert_attributes(struct.pack('<H',value),{kind:RULES[names[kind]][0]})
            off = 4*index
            if result[off:off+4] not in (bytes(4),converted):
                raise ValueError(f'Unexpected {symbol} attribute at {index}')
            result[off:off+4] = converted
        file.write_bytes(result)


def install(game, hns):
    data = game/'data'
    town_path = data/'maps/Johto_AzaleaTown/map.json'
    town = read(town_path)
    door, = [w for w in read(hns/'data/maps/AzaleaTown/map.json')['warp_events']
             if w['dest_map'] == 'MAP_SLOWPOKE_WELL_B1F']
    entry = dict(door,dest_map='MAP_JOHTO_SLOWPOKE_WELL_B1F')
    if entry not in town['warp_events']:
        if any((w['x'],w['y']) == (door['x'],door['y']) for w in town['warp_events']):
            raise ValueError('Well entrance occupied')
        town['warp_events'].append(entry)
    slot = str(town['warp_events'].index(entry))
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    groups = read(data/'maps/map_groups.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    usage = defaultdict(set)
    for floor in (1,2):
        area = read(hns/f'data/maps/SlowpokeWell_B{floor}F/map.json')
        name = 'Johto_'+area['name']
        layout = refs[area['layout']]
        spec = dict(layout,id='LAYOUT_JOHTO_'+layout['id'][7:],name=name+'_Layout',
                    primary_tileset='gTileset_'+TILESETS[layout['primary_tileset']][0],
                    secondary_tileset='gTileset_'+TILESETS[layout['secondary_tileset']][0],
                    border_width=2,border_height=2)
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/layout[field]
            spec[field] = f'data/layouts/{name}/{path.name}'
            target = game/spec[field]
            target.parent.mkdir(exist_ok=True,parents=True)
            content = path.read_bytes()
            target.write_bytes(content)
            for value in words(content):
                block = value & 1023
                if block < 640:
                    usage[layout['primary_tileset']].add(block)
                else:
                    usage[layout['secondary_tileset']].add(block-640)
        if not any(l.get('id') == spec['id'] for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        for w in area['warp_events']:
            if w['dest_map'] == 'MAP_AZALEA_TOWN':
                w['dest_warp_id'] = slot
            w['dest_map'] = 'MAP_JOHTO_'+w['dest_map'][4:]
        area.update(id='MAP_JOHTO_'+area['id'][4:],name=name,layout=spec['id'],music='MUS_VICTORY_ROAD',
                    region_map_section=town['region_map_section'],show_map_name=False,
                    requires_flash=False,weather='WEATHER_NONE',allow_cycling=False,allow_escaping=False,
                    battle_scene='MAP_BATTLE_SCENE_NORMAL',object_events=[],coord_events=[],bg_events=[],
                    connections=None,floor_number=-floor)
        folder = data/'maps'/name
        write(folder/'map.json',area)
        (folder/'scripts.inc').write_bytes((name+'_MapScripts::\n\t.byte 0\n').encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    fill_unused(game,hns,usage)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    write(town_path,town)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
