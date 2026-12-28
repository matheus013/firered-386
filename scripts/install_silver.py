"""Connect Route 28 to a compact Mt. Silver ascent with an icy summit."""
import argparse
import install_johto_route_centers
from collections import defaultdict
from pathlib import Path
import struct

from install_johto_pilot import TILESETS
from install_slowpoke_well import fill_unused
from install_union_cave import read, write
from region_groups import register_map, JOHTO_ROOMS
from region_tilesets import words

OUT, LOWER, MIDDLE, UPPER, TOP, CAVE, CACHE = (
    'MAP_JOHTO_MT_SILVER_' + suffix for suffix in
    ('OUTSIDE', '1F', '2F', '3F', 'SUMMIT', 'BASIN', 'ALCOVE'))
# Local HNS layouts, shortened so the ascent does not require Rock Climb.
AREAS = [
    (OUT, 'Outside', 0, [(17, 7, LOWER, 0)]),
    (LOWER, '1F_WaterfallRoom', 1, [(43, 46, OUT, 0), (44, 31, MIDDLE, 0),
                                      (13, 4, CAVE, 0), (31, 31, CACHE, 0)]),
    (MIDDLE, '2F', 2, [(25, 36, LOWER, 1), (25, 1, UPPER, 0)]),
    (UPPER, '3F', 3, [(32, 15, MIDDLE, 1), (12, 1, TOP, 0)]),
    (TOP, 'Summit', 4, [(10, 21, UPPER, 1)]),
    (CAVE, '1F_MoltresRoom', 1, [(17, 32, LOWER, 2)]),
    (CACHE, '1F_ItemRoom', 1, [(10, 10, LOWER, 3)]),
]


def summit():
    # Build a narrow ridge with twin outcrops using the installed Ice Path tiles.
    grid = [[0x691] * 21 for _ in range(27)]
    for y in range(4, 22):
        radius = 4 if y < 10 or y >= 18 else 2
        for x in range(10-radius, 11+radius):
            grid[y][x] = 0x32D9
        grid[y][9-radius], grid[y][11+radius] = 0x692, 0x690
    grid[3][5:16] = [0x69B] + [0x699]*9 + [0x69C]
    for x in (7, 13):
        grid[6][x] = grid[19][x] = 0x683
    grid[21][10] = 0x3287
    grid[22][9:12] = [0x6C8, 0x6C9, 0x6CA]
    return [tile for row in grid for tile in row]


def install(game, hns):
    data = game/'data'
    maps = data/'maps'
    route_file = maps/'Johto_Route28/map.json'
    route = read(route_file)
    link = dict(map=OUT, direction='left', offset=-6)
    if link not in route['connections']:
        if any(c['direction'] == 'left' for c in route['connections']):
            raise ValueError('Route 28 west exit already occupied')
        route['connections'].append(link)
    groups = read(maps/'map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    usage = defaultdict(set)
    for area, suffix, floor, doors in AREAS:
        name = 'Johto_MtSilver_' + suffix
        if area == TOP:
            primary, secondary = 'gTileset_Johto_General', 'gTileset_Cave_Ice'
            width, height = 21, 27
            tiles, border = summit(), [0x691]*4
        else:
            source = read(hns/f'data/maps/MtSilver_{suffix}/map.json')
            ref = refs[source['layout']]
            primary, secondary = ref['primary_tileset'], ref['secondary_tileset']
            width, height = ref['width'], ref['height']
            tiles = list(words((hns/ref['blockdata_filepath']).read_bytes()))
            border = list(words((hns/ref['border_filepath']).read_bytes()))
            if area == LOWER:
                # Surf can launch only from elevation 3. Lower the isolated
                # shelf between the two falls without changing its artwork.
                for y in range(20, 26):
                    for x in range(8, 26):
                        i = y * width + x
                        if tiles[i] & 0xFC00 == 0x4000:
                            tiles[i] -= 0x1000
                tiles[30*width+44] = 0x68C
                tiles[31*width+44] = 0x294
                for x,y in [(53,10),(51,27),(49,35),(30,1)]:
                    tiles[y*width+x] = 0x699 if y == 1 else 0x32D9
            if area == MIDDLE:
                for x in (10,11):
                    for y in (8,9):
                        tiles[y*width+x] = 0x3284
                for x,y in [(26,48),(35,48),(48,31),(48,25),(48,17)]:
                    tiles[y*width+x] = 0x32D9
        spec = dict(id=area.replace('MAP_', 'LAYOUT_', 1), name=name+'_Layout',
                    width=width, height=height, border_width=2, border_height=2,
                    primary_tileset='gTileset_'+TILESETS[primary][0],
                    secondary_tileset='gTileset_'+TILESETS[secondary][0])
        for key, filename, blocks in [('blockdata_filepath','map.bin',tiles), ('border_filepath','border.bin',border)]:
            spec[key] = f'data/layouts/{name}/{filename}'
            path = game/spec[key]
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(struct.pack(f'<{len(blocks)}H', *blocks))
            for value in blocks:
                tile = value & 1023
                usage[primary if tile < 640 else secondary].add(tile % 640)
        if spec not in layouts['layouts']:
            if any(l.get('id') == spec['id'] for l in layouts['layouts']):
                raise ValueError('Layout collision: '+name)
            layouts['layouts'].append(spec)
        warps = [dict(x=x,y=y,elevation=0,dest_map=dest,dest_warp_id=str(slot)) for x,y,dest,slot in doors]
        links = [dict(map=route['id'],offset=6,direction='right')] if area == OUT else None
        room = dict(route,id=area,name=name,layout=spec['id'],music='MUS_VICTORY_ROAD',
                    show_map_name=False,allow_cycling=False,allow_escaping=False,
                    map_type='MAP_TYPE_ROUTE' if area in (OUT, TOP) else 'MAP_TYPE_UNDERGROUND',
                    weather='WEATHER_SNOW' if area == TOP else 'WEATHER_NONE',
                    floor_number=floor,connections=links,warp_events=warps,
                    object_events=[],coord_events=[],bg_events=[])
        folder = maps/name
        write(folder/'map.json',room)
        (folder/'scripts.inc').write_bytes(f'{name}_MapScripts::\n\t.byte 0\n'.encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    fill_unused(game,hns,usage)
    write(maps/'map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    write(route_file,route)
    (data/'event_scripts.s').write_bytes(scripts.encode())
    install_johto_route_centers.silver(game)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
