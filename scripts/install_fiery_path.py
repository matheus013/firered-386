"""Connect both ends of Fiery Path without changing existing Route 112 warp IDs."""
from install_jagged_pass import DATA, MAPS, LAYOUTS, SOURCE, convert, person, read, write, register_map


def install():
    symbol = convert('lavaridge', 'fiery', ['FieryPath'])
    layouts = read(LAYOUTS / 'layouts.json')
    groups = read(MAPS / 'map_groups.json')
    name = 'Hoenn_FieryPath'
    key = 'LAYOUT_HOENN_FIERY_PATH'
    if not any(row.get('id') == key for row in layouts['layouts']):
        layouts['layouts'].append(dict(id=key, name=name+'_Layout', width=35, height=38,
            primary_tileset='gTileset_HoennPilotGeneral', secondary_tileset=symbol,
            border_width=2, border_height=2, blockdata_filepath=f'data/layouts/{name}/map.bin',
            border_filepath=f'data/layouts/{name}/border.bin'))
    register_map(groups, 'gMapGroup_HoennInteriors', name)
    cave = read(SOURCE / 'data/maps/FieryPath/map.json')
    cave.update(id='MAP_HOENN_FIERY_PATH', name=name, layout=key,
                music='MUS_VICTORY_ROAD', region_map_section='MAPSEC_ROUTE_112',
                battle_scene='MAP_BATTLE_SCENE_NORMAL', weather='WEATHER_NONE',
                show_map_name=False, floor_number=0, connections=None,
                object_events=[person('SCIENTIST', 27, 34, 'FieryResearch')])
    road = MAPS / 'Hoenn_Route112/map.json'
    route = read(road)
    reference = read(SOURCE / 'data/maps/Route112/map.json')
    for slot, inside in enumerate(cave['warp_events']):
        door = reference['warp_events'][int(inside['dest_warp_id'])]
        assert door['dest_map'] == 'MAP_FIERY_PATH' and int(door['dest_warp_id']) == slot
        entry = dict(door, dest_map=cave['id'])
        if entry not in route['warp_events']:
            assert not any((w['x'], w['y']) == (entry['x'], entry['y']) for w in route['warp_events'])
            route['warp_events'].append(entry)
        inside.update(dest_map=route['id'], dest_warp_id=str(route['warp_events'].index(entry)))
    write(road, route)
    write(MAPS / name / 'map.json', cave)
    write(LAYOUTS / 'layouts.json', layouts)
    write(MAPS / 'map_groups.json', groups)
    source = DATA / 'event_scripts.s'
    text = source.read_bytes().decode()
    line = f'\t.include "data/maps/{name}/scripts.inc"\n'
    if line not in text:
        source.write_bytes((text.rstrip()+'\n'+line).encode())


if __name__ == '__main__':
    install()
