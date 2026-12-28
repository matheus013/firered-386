"""Install the Granite Cave loop without renumbering any shared cave tiles."""
from pathlib import Path
import argparse
import struct
from hoenn_public import register
from install_hoenn_houses import read, write, install_tiles, words, GROUP
from region_groups import register_map

# Cracked floors are stable here. FireRed has no Mach Bike puzzle.
BEHAVIOR = dict(MB_NORMAL=0, MB_CAVE=8, MB_LADDER=0x61, MB_IMPASSABLE_NORTH=0x32,
                MB_JUMP_WEST=0x39, MB_JUMP_EAST=0x38, MB_JUMP_SOUTH=0x3b,
                MB_JUMP_SOUTHWEST=0, MB_NON_ANIMATED_DOOR=0x60,
                MB_SOUTH_ARROW_WARP=0x65, MB_CRACKED_FLOOR=0)


def install(game, source):
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    route = data/'maps/Hoenn_Route106/map.json'
    coast = read(route)
    entrance = read(source/'data/maps/Route106/map.json')['warp_events'][0]
    assert entrance['dest_map'] == 'MAP_GRANITE_CAVE_1F'
    door = dict(entrance, dest_map='MAP_HOENN_GRANITE_CAVE_1F')
    if door not in coast['warp_events']:
        coast['warp_events'].append(door)
    slot = str(coast['warp_events'].index(door))
    refs = {l['id']:l for l in read(source/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    rooms = [read(source/f'data/maps/GraniteCave_{key}/map.json')
             for key in ('1F','B1F','B2F','StevensRoom')]
    fields = ('border_filepath','blockdata_filepath')
    used = {v & 1023 for room in rooms for key in fields
            for v in words((source/refs[room['layout']][key]).read_bytes())}
    ids = install_tiles(game, source, used, secondary='cave', target_name='granite',
                        behaviors=BEHAVIOR, general=True)
    symbol = register(game,'granite')
    for room, floor in zip(rooms, (1,-1,-2,0)):
        name = 'Hoenn_'+room['name']
        layout = refs[room['layout']]
        spec = dict(layout, id=layout['id'].replace('LAYOUT_', 'LAYOUT_HOENN_',1),
                    name=name+'_Layout', primary_tileset='gTileset_HoennPilotGeneral',
                    secondary_tileset=symbol, border_width=2, border_height=2)
        for field in fields:
            spec[field] = 'data/layouts/'+name+'/'+Path(layout[field]).name
            dest = game/spec[field]
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_bytes(b''.join(struct.pack('<H',(v&0xfc00)|ids.get(v&1023,v&1023))
                                      for v in words((source/layout[field]).read_bytes())))
        if not any(l.get('id') == spec['id'] for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        area = dict(room, id=room['id'].replace('MAP_', 'MAP_HOENN_',1), name=name,
                    layout=spec['id'], music='MUS_VICTORY_ROAD', weather='WEATHER_NONE',
                    requires_flash=False, allow_escaping=False, floor_number=floor,
                    battle_scene='MAP_BATTLE_SCENE_NORMAL', object_events=[],coord_events=[],bg_events=[])
        for warp in area['warp_events']:
            if warp['dest_map'] == 'MAP_ROUTE106':
                warp['dest_warp_id'] = slot
            warp['dest_map'] = warp['dest_map'].replace('MAP_', 'MAP_HOENN_',1)
        folder = data/'maps'/name
        write(folder/'map.json',area)
        (folder/'scripts.inc').write_bytes((name+'_MapScripts::\n\t.byte 0\n').encode())
        register_map(groups, GROUP, name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    write(route,coast)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()
    install(args.game,args.source)
