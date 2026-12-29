"""Install all six connected Hoenn Safari habitats and the lodge on Route 121."""
from pathlib import Path
import struct
from install_chimney import GAME, SOURCE
from hoenn_public import register, person
from install_hoenn_houses import BEHAVIORS, GROUP, install_tiles, read, write, words
from region_groups import register_map

ZONES = ('South', 'Southwest', 'Northwest', 'North', 'Northeast', 'Southeast', 'RestHouse')
GATE = 'Hoenn_Route121_SafariZoneEntrance'


def install():
    data = GAME/'data'
    maps = data/'maps'
    groups = read(maps/'map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    scripts = (data/'event_scripts.s').read_bytes().decode()
    refs = {row['id']: row for row in read(SOURCE/'data/layouts/layouts.json')['layouts'] if 'id' in row}
    source = [read(SOURCE/'data/maps'/('SafariZone_'+region)/'map.json') for region in ZONES]
    fields = ('blockdata_filepath', 'border_filepath')
    used = {v & 1023 for area in source[:-1] for key in fields
            for v in words((SOURCE/refs[area['layout']][key]).read_bytes())}
    remap = install_tiles(GAME, SOURCE, used, secondary='lilycove', target_name='safarireserve',
                          general=True, behaviors=dict(BEHAVIORS, MB_HORIZONTAL_RAIL=0,
                          MB_ISOLATED_HORIZONTAL_RAIL=0, MB_BUMPY_SLOPE=0, MB_POKEBLOCK_FEEDER=0,
                          MB_ANIMATED_DOOR=0x69, MB_POND_WATER=0x10))
    secondary = register(GAME, 'safarireserve')
    gate = read(maps/GATE/'map.json')
    gate['warp_events'] = gate['warp_events'][:2] + [
        dict(x=x, y=5, elevation=0, dest_map='MAP_HOENN_SAFARI_ZONE_SOUTH', dest_warp_id='0')
        for x in (2, 3)]
    gate['object_events'] = gate['object_events'][:1] + [person('WOMAN_2', 5, 3, 'SafariReception')]
    write(maps/GATE/'map.json',gate)
    for ref in source:
        lodge = ref['name']=='SafariZone_RestHouse'
        name = 'Hoenn_'+ref['name']
        room = read(maps/('Hoenn_PacifidlogTown_House1' if lodge else 'Hoenn_Route121')/'map.json')
        room.update(name=name, id=ref['id'].replace('MAP_', 'MAP_HOENN_', 1), connections=ref['connections'],
                    object_events=[], bg_events=[], coord_events=[], region_map_section='MAPSEC_SAFARI_ZONE',
                    allow_cycling=not lodge, allow_escaping=False, show_map_name=False)
        for edge in room['connections'] or ():
            edge['map'] = edge['map'].replace('MAP_', 'MAP_HOENN_', 1)
        if lodge:
            room['object_events'] = [person('SCIENTIST', 6, 4, 'SafariLodge')]
        else:
            room['warp_events'] = ref['warp_events']
            src = refs[ref['layout']]
            layout = dict(src, id=src['id'].replace('LAYOUT_', 'LAYOUT_HOENN_', 1), name=name+'_Layout',
                          border_width=2, border_height=2, primary_tileset='gTileset_HoennPilotGeneral',
                          secondary_tileset=secondary)
            room['layout'] = layout['id']
            for field in fields:
                layout[field] = 'data/layouts/'+name+'/'+Path(src[field]).name
                dest = GAME/layout[field]
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(b''.join(struct.pack('<H',(v & 0xfc00)|remap.get(v & 1023,v & 1023))
                                          for v in words((SOURCE/src[field]).read_bytes())))
            if not any(l.get('id') == layout['id'] for l in layouts['layouts']):
                layouts['layouts'].append(layout)
            room['bg_events'] = [dict(type='sign', x=i % 40, y=i // 40, elevation=0,
                player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script='HoennSafari_Feeder')
                for i, value in enumerate(words((GAME/layout['blockdata_filepath']).read_bytes()))
                if value & 1023 == 651]
            room['object_events'] = [obj for obj in ref['object_events']
                                     if obj['graphics_id']=='OBJ_EVENT_GFX_BREAKABLE_ROCK']
            for obj in room['object_events']:
                obj.update(type='object', graphics_id='OBJ_EVENT_GFX_ROCK_SMASH_ROCK',
                           movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0)
        for warp in room['warp_events']:
            warp['dest_map'] = ('MAP_HOENN_SAFARI_ZONE_SOUTHWEST' if lodge else
                                warp['dest_map'].replace('MAP_', 'MAP_HOENN_', 1))
            warp['dest_warp_id'] = '2' if ref['name']=='SafariZone_South' else '0'
        register_map(groups, GROUP, name)
        write(maps/name/'map.json',room)
        inc = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if inc not in scripts:
            scripts += inc
        script = maps/name/'scripts.inc'
        if not script.exists():
            script.write_bytes(f'{name}_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, HoennSafari_Enter\n\t.byte 0\n'.encode())
    write(maps/'map_groups.json', groups)
    write(data/'layouts/layouts.json', layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())
    out = GAME/'src/data/wild_encounters.json'
    wild = read(out)
    dest = wild['wild_encounter_groups'][0]['encounters']
    for table in read(SOURCE/'src/data/wild_encounters.json')['wild_encounter_groups'][0]['encounters']:
        if not table['map'].startswith('MAP_SAFARI_ZONE_'):
            continue
        table['map'] = table['map'].replace('MAP_', 'MAP_HOENN_', 1)
        table['base_label'] = 'gHoenn'+table['base_label'][1:]+'_Pilot'
        existing = next((t for t in dest if t['map']==table['map']), None)
        if existing is None:
            dest.append(table)
        elif 'rock_smash_mons' in table:
            existing['rock_smash_mons'] = table['rock_smash_mons']
    write(out, wild)


if __name__ == '__main__':
    install()
