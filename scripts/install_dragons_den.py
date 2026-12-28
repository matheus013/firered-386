"""Append Dragon's Den, retaining Blackthorn's existing warp numbers."""
import argparse
from collections import defaultdict
from pathlib import Path
import shutil
import struct

from install_johto_gyms import read, write, tileset
from install_johto_pilot import TILESETS, RULES
from region_groups import register_map, JOHTO_ROOMS
from region_tilesets import words, behavior_names, convert_attributes


def install(game, hns):
    data = game/'data'
    town_path = data/'maps/Johto_BlackthornCity/map.json'
    town = read(town_path)
    door, = [w for w in read(hns/'data/maps/BlackthornCity/map.json')['warp_events']
             if w['dest_map'] == 'MAP_DRAGONS_DEN_ENTRANCE']
    entry = dict(door, dest_map='MAP_JOHTO_DRAGONS_DEN_ENTRANCE')
    if entry not in town['warp_events']:
        assert not any((w['x'],w['y']) == (26,12) for w in town['warp_events'])
        town['warp_events'].append(entry)
    slot = str(town['warp_events'].index(entry))
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    groups = read(data/'maps/map_groups.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    secondary = defaultdict(set)
    for part in ('Entrance','Cavern','Shrine'):
        area = read(hns/f'data/maps/DragonsDen_{part}/map.json')
        name = 'Johto_'+area['name']
        key = 'dragons_den_shrine' if part == 'Shrine' else 'cave_dragons_den'
        layout = refs[area['layout']]
        primary, src, dst, _ = TILESETS[layout['primary_tileset']]
        spec = dict(layout,id='LAYOUT_JOHTO_'+layout['id'][7:],name=name+'_Layout',
                    primary_tileset='gTileset_'+primary, border_width=2,border_height=2,
                    secondary_tileset='gTileset_Johto'+key.title().replace('_',''))
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/layout[field]
            spec[field] = f'data/layouts/{name}/{path.name}'
            target = game/spec[field]
            target.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(path,target)
            secondary[key].update((i&1023)-640 for i in words(path.read_bytes()) if i&1023 >= 640)
        if part == 'Cavern':
            # The original pilot zeroes attributes for unused primary shoreline tiles.
            attr = words((hns/'data/tilesets'/src/'metatile_attributes.bin').read_bytes())
            file = data/'tilesets'/dst/'metatile_attributes.bin'
            out = bytearray(file.read_bytes())
            for i in {v&1023 for v in words((game/spec['blockdata_filepath']).read_bytes()) if v&1023 < 640}:
                kind = attr[i]&255
                if names[kind] == 'MB_OCEAN_WATER':
                    out[4*i:4*i+4] = convert_attributes(struct.pack('<H',attr[i]),{kind:RULES[names[kind]][0]})
            file.write_bytes(out)
        if not any(l.get('id') == spec['id'] for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        for w in area['warp_events']:
            if w['dest_map'] == 'MAP_BLACKTHORN_CITY':
                w['dest_warp_id'] = slot
            w['dest_map'] = 'MAP_JOHTO_'+w['dest_map'][4:]
        area.update(id='MAP_JOHTO_'+area['id'][4:],name=name,layout=spec['id'],music='MUS_VICTORY_ROAD',
                    region_map_section=town['region_map_section'],show_map_name=False,
                    requires_flash=False,weather='WEATHER_NONE',allow_cycling=False,allow_escaping=False,
                    battle_scene='MAP_BATTLE_SCENE_NORMAL',object_events=[],coord_events=[],bg_events=[],
                    connections=None,floor_number=0)
        folder = data/'maps'/name
        # Keep local story NPCs and scripts when refreshing the cave geometry.
        if (folder/'map.json').is_file():
            area['object_events'] = read(folder/'map.json')['object_events']
        write(folder/'map.json',area)
        if not (folder/'scripts.inc').exists():
            (folder/'scripts.inc').write_bytes((name+'_MapScripts::\n\t.byte 0\n').encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    for key,used in secondary.items():
        tileset(game,hns,key,used,names,rules={k:v[0] for k,v in RULES.items()},
                prefix='johto_',label='Johto'+key.title().replace('_',''))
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
