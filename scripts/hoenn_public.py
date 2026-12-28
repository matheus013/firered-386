"""Shared installer for Hoenn public buildings with independent secondary tilesets."""
if __package__:
    from .region_groups import register_map
else:
    from region_groups import register_map
from pathlib import Path
import struct
import re

from install_hoenn_houses import BEHAVIORS, GROUP, install_tiles, read, words, write


def person(sprite, x, y, script):
    return dict(type='object', graphics_id='OBJ_EVENT_GFX_'+sprite, x=x, y=y, elevation=3,
                movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
                trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0',
                script=script, flag='0')


def register(game, target):
    symbol = 'HoennPilot'+target.title()
    for file in ('graphics.h','metatiles.h','headers.h'):
        p = game/'src/data/tilesets'/file
        source = p.read_text(encoding='utf8')
        if re.search(re.escape(symbol)+r'\b', source):
            continue
        start = source.rindex('const ',0,source.index('HoennPilotLab'))
        template = source[start:source.index('\n\n',start)]
        block = template.replace('HoennPilotLab',symbol).replace('hoenn_pilot_lab','hoenn_pilot_'+target)
        p.write_bytes((source.rstrip()+'\n\n'+block+'\n').encode())
    return 'gTileset_'+symbol


def install_buildings(game, source, city, buildings, activities, *, layout_overrides=None):
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    ref = {l['id']:l for l in read(source/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    town = read(data/f'maps/Hoenn_{city}/map.json')
    old = read(source/f'data/maps/{city}/map.json')
    for secondary,target,keys in buildings:
        rooms = {key:read(source/f'data/maps/{city}_{key}/map.json') for key in keys}
        for key, h in rooms.items():
            if layout_overrides and key in layout_overrides:
                h['layout'] = layout_overrides[key]
        fields = ('blockdata_filepath','border_filepath')
        used = {v&1023 for h in rooms.values() for k in fields
                for v in words((source/ref[h['layout']][k]).read_bytes())}
        primary, = {ref[h['layout']]['primary_tileset'] for h in rooms.values()}
        if primary not in ('gTileset_General','gTileset_Building'):
            raise ValueError(f'{city} {target}: unsupported primary tileset {primary}')
        general = primary == 'gTileset_General'
        remap = install_tiles(game,source,used,secondary=secondary,target_name=target,general=general,
                              behaviors=dict(BEHAVIORS, MB_NON_ANIMATED_DOOR=0x60, MB_SHOP_SHELF=0x82,
                                             MB_TRASH_CAN=0x9A, MB_BLUEPRINT=0x93,
                                             MB_IMPASSABLE_EAST=0x30, MB_IMPASSABLE_WEST=0x31,
                                             MB_INDOOR_ENCOUNTER=0, MB_SLOT_MACHINE=0, MB_ROULETTE=0,
                                             MB_PC=0x83, MB_ANIMATED_DOOR=0x69))
        symbol = register(game,target)
        for key,h in rooms.items():
            l = ref[h['layout']]
            name = 'Hoenn_'+h['name']
            lid = l['id'].replace('LAYOUT_', 'LAYOUT_HOENN_',1)
            layout_name = 'Hoenn_'+Path(l['blockdata_filepath']).parent.name
            layout = dict(id=lid,name=layout_name+'_Layout',width=l['width'],height=l['height'],
                          border_width=2,border_height=2,
                          primary_tileset='gTileset_HoennPilotGeneral' if general else 'gTileset_HoennPilotBuilding',
                          secondary_tileset=symbol)
            for field in fields:
                layout[field] = f'data/layouts/{layout_name}/'+Path(l[field]).name
                dest = game/layout[field]
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_bytes(b''.join(struct.pack('<H',(v&0xfc00)|remap.get(v&1023,v&1023))
                                          for v in words((source/l[field]).read_bytes())))
            if not any(e.get('id') == lid for e in layouts['layouts']):
                layouts['layouts'].append(layout)
            area = dict(h,id=h['id'].replace('MAP_','MAP_HOENN_',1),name=name,layout=lid,
                        music='MUS_PALLET',weather='WEATHER_NONE',battle_scene='MAP_BATTLE_SCENE_NORMAL',
                        floor_number=int(key[-2]) if key.endswith('F') and key[-2].isdigit() else 0,
                        object_events=[],coord_events=[],bg_events=[],warp_events=[])
            for warp in h['warp_events']:
                # The reference has two unused exits below the shared harbor layout.
                # Their exterior leads to open water, not the public entrance.
                if (name == 'Hoenn_SlateportCity_Harbor' and warp['y'] == layout['height']
                        and warp['x'] in (19, 20) and warp['dest_warp_id'] == '9'):
                    continue
                if not (0 <= warp['x'] < layout['width'] and 0 <= warp['y'] < layout['height']):
                    raise ValueError(f'{name}: exit outside the layout')
                slot = warp['dest_warp_id']
                if warp['dest_map'] == old['id']:
                    door = old['warp_events'][int(slot)]
                    assert door['dest_map'] == h['id']
                    entry = dict(door,dest_map=area['id'])
                    if entry not in town['warp_events']:
                        if any((e['x'],e['y'])==(door['x'],door['y']) for e in town['warp_events']):
                            raise ValueError(f'{key}: door already occupied')
                        town['warp_events'].append(entry)
                    slot = str(town['warp_events'].index(entry))
                area['warp_events'].append(dict(warp,dest_map=warp['dest_map'].replace('MAP_','MAP_HOENN_',1),
                                                dest_warp_id=slot))
            folder = data/'maps'/name
            content = activities(key,area)
            write(folder/'map.json',area)
            (folder/'scripts.inc').write_bytes(content.encode())
            register_map(groups, GROUP, name)
            include = f'\t.include "data/maps/{name}/scripts.inc"\n'
            if include not in scripts:
                anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
                scripts = scripts.replace(anchor,anchor+include,1)
    write(data/f'maps/Hoenn_{city}/map.json',town)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


def connect_shared_house(game,source,city,key,activities):
    data = game/'data'
    house = read(source/f'data/maps/{city}_{key}/map.json')
    town = read(data/f'maps/Hoenn_{city}/map.json')
    ref = read(source/f'data/maps/{city}/map.json')
    layout = house['layout'].replace('LAYOUT_', 'LAYOUT_HOENN_',1)
    assert any(l.get('id')==layout for l in read(data/'layouts/layouts.json')['layouts'])
    door, = [w for w in ref['warp_events'] if w['dest_map']==house['id']]
    name = 'Hoenn_'+house['name']
    mid = house['id'].replace('MAP_','MAP_HOENN_',1)
    entry = dict(door,dest_map=mid)
    if entry not in town['warp_events']:
        if any((w['x'],w['y'])==(entry['x'],entry['y']) for w in town['warp_events']):
            raise ValueError(f'{city} house entrance occupied')
        town['warp_events'].append(entry)
    assert all(w['dest_map']==town['id'].replace('MAP_HOENN_', 'MAP_',1) for w in house['warp_events'])
    slot = str(town['warp_events'].index(entry))
    area = dict(house,name=name,id=mid,layout=layout,music='MUS_PALLET',weather='WEATHER_NONE',
                battle_scene='MAP_BATTLE_SCENE_NORMAL',floor_number=0,coord_events=[],bg_events=[],
                warp_events=[dict(w,dest_map=town['id'],dest_warp_id=slot) for w in house['warp_events']])
    folder = data/'maps'/name
    content = activities(key,area)
    write(folder/'map.json',area)
    (folder/'scripts.inc').write_bytes(content.encode())
    write(data/f'maps/Hoenn_{city}/map.json',town)
    groups = read(data/'maps/map_groups.json')
    register_map(groups, GROUP, name)
    write(data/'maps/map_groups.json',groups)
    p = data/'event_scripts.s'
    scripts = p.read_text(encoding='utf8')
    include = f'\t.include "data/maps/{name}/scripts.inc"\n'
    if include not in scripts:
        anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
        p.write_bytes(scripts.replace(anchor,anchor+include,1).encode())
