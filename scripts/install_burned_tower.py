"""Install Burned Tower, including the central drop and the return ladder."""
import argparse
from pathlib import Path
import struct

from install_johto_gyms import read, write, tileset
from install_johto_pilot import RULES
from region_groups import register_map, JOHTO_ROOMS
from region_tilesets import words, behavior_names


def install(game, hns):
    data = game/'data'
    town_path = data/'maps/Johto_EcruteakCity/map.json'
    town = read(town_path)
    door, = [w for w in read(hns/'data/maps/EcruteakCity/map.json')['warp_events']
             if w['dest_map'] == 'MAP_BURNED_TOWER_1F']
    entry = dict(door, dest_map='MAP_JOHTO_BURNED_TOWER_1F')
    if entry not in town['warp_events']:
        if any((w['x'],w['y']) == (door['x'],door['y']) for w in town['warp_events']):
            raise ValueError('Burned Tower entrance occupied')
        town['warp_events'].append(entry)
    slot = str(town['warp_events'].index(entry))
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    groups = read(data/'maps/map_groups.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    used = set()
    for floor in ('1F','B1F'):
        area = read(hns/f'data/maps/BurnedTower_{floor}/map.json')
        name = 'Johto_'+area['name']
        layout = refs[area['layout']]
        spec = dict(layout,id='LAYOUT_JOHTO_'+layout['id'][7:],name=name+'_Layout',
                    primary_tileset='gTileset_JohtoPilotBuilding', border_width=2,border_height=2,
                    secondary_tileset='gTileset_JohtoBurnedTower')
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/layout[field]
            spec[field] = f'data/layouts/{name}/{path.name}'
            target = game/spec[field]
            target.parent.mkdir(exist_ok=True,parents=True)
            raw = bytearray(path.read_bytes())
            if floor == '1F' and field == 'blockdata_filepath':
                # HNS normally exposes this opening during a story event.
                offset = 2 * (12 * layout['width'] + 16)
                assert struct.unpack_from('<H',raw,offset)[0] == 0x3280
                struct.pack_into('<H',raw,offset,0x337e)
            target.write_bytes(raw)
            used.update((i&1023)-640 for i in words(raw) if i&1023 >= 640)
        if not any(l.get('id') == spec['id'] for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        # A one-way fall uses the destination coordinates directly.
        hole = area['warp_events'].pop()
        assert (hole['x'],hole['y']) == (16,12)
        for w in area['warp_events']:
            if w['dest_map'] == 'MAP_ECRUTEAK_CITY':
                w['dest_warp_id'] = slot
            w['dest_map'] = 'MAP_JOHTO_'+w['dest_map'][4:]
        area.update(id='MAP_JOHTO_'+area['id'][4:],name=name,layout=spec['id'],music='MUS_VICTORY_ROAD',
                    region_map_section=town['region_map_section'],show_map_name=False,
                    requires_flash=False,weather='WEATHER_NONE',allow_cycling=False,allow_escaping=False,
                    battle_scene='MAP_BATTLE_SCENE_NORMAL',object_events=[],coord_events=[],bg_events=[],
                    connections=None,floor_number=1 if floor=='1F' else -1)
        events = name+'_MapScripts::\n\t.byte 0\n'
        if floor == '1F':
            area['coord_events'].append(dict(type='trigger',x=16,y=12,elevation=0,var='VAR_TEMP_0',
                                             var_value='0',script=name+'_Fall'))
            events += ('\n'+name+'_Fall::\n\tlockall\n\tplayse SE_FALL\n'
                       '\twarphole MAP_JOHTO_BURNED_TOWER_B1F\n\twaitstate\n\treleaseall\n\tend\n')
        folder = data/'maps'/name
        write(folder/'map.json',area)
        (folder/'scripts.inc').write_bytes(events.encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    rules = {k:v[0] for k,v in RULES.items()}
    rules['MB_MT_PYRE_HOLE'] = 0
    tileset(game,hns,'burned_tower',used,behavior_names(hns/'include/constants/metatile_behaviors.h'),
            rules=rules,prefix='johto_',label='JohtoBurnedTower')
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
