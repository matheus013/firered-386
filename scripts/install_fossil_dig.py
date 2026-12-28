"""Connect the fossil dig to Route 114 without renumbering existing doors."""
from install_jagged_pass import DATA, LAYOUTS, MAPS, SOURCE, TILES, convert, read, write, register_map, person
import struct


def install():
    layouts = read(LAYOUTS/'layouts.json')
    groups = read(MAPS/'map_groups.json')
    includes = DATA/'event_scripts.s'
    text = includes.read_bytes().decode()
    house = MAPS/'Hoenn_Route114_FossilManiacsHouse/map.json'
    home = read(house)
    home['object_events'][0]['x'] = 3
    home['warp_events'] = home['warp_events'][:2] + [dict(
        x=4, y=1, elevation=0, dest_map='MAP_HOENN_ROUTE114_FOSSIL_MANIACS_TUNNEL', dest_warp_id='0')]
    write(house, home)
    for name, base, target, width, height in (
            ('Route114_FossilManiacsTunnel', 'fallarbor', 'fossildig', 13, 26),
            ('DesertUnderpass', 'cave', 'underpass', 139, 23)):
        symbol = convert(base, target, [name])
        area = read(SOURCE/f'data/maps/{name}/map.json')
        dest = 'Hoenn_' + name
        area.update(name=dest, id=area['id'].replace('MAP_', 'MAP_HOENN_', 1),
                    layout=area['layout'].replace('LAYOUT_', 'LAYOUT_HOENN_', 1),
                    music='MUS_VICTORY_ROAD', region_map_section='MAPSEC_ROUTE_114',
                    allow_escaping=False, show_map_name=False, allow_running=True,
                    coord_events=[], floor_number=0)
        if name == 'DesertUnderpass':
            npc = person('FOSSIL', 132, 10, 'Underpass_Inspect')
            npc.update(flag='FLAG_HIDE_HOENN_UNDERPASS_FOSSIL', elevation=0)
        else:
            npc = person('HIKER', 5, 3, 'FossilDig_Talk')
        area['object_events'] = [npc]
        folder = MAPS/dest
        folder.mkdir(exist_ok=True)
        tiles = (LAYOUTS/dest/'map.bin').read_bytes()
        path = TILES/f'hoenn_pilot_{target}/metatile_attributes.bin'
        attrs = bytearray(path.read_bytes())
        for warp in area['warp_events']:
            warp['dest_map'] = warp['dest_map'].replace('MAP_', 'MAP_HOENN_', 1)
            idx = warp['y']*width + warp['x']
            tile = struct.unpack_from('<H', tiles, idx*2)[0] & 1023
            assert tile >= 640
            attrs[(tile-640)*4] = 0x60 if warp['y'] == 2 else 0x65
        path.write_bytes(attrs)
        write(folder/'map.json', area)
        if not any(item.get('id') == area['layout'] for item in layouts['layouts']):
            layouts['layouts'].append(dict(id=area['layout'], name=dest+'_Layout', width=width, height=height,
                border_width=2, border_height=2, primary_tileset='gTileset_HoennPilotGeneral',
                secondary_tileset=symbol, border_filepath=f'data/layouts/{dest}/border.bin',
                blockdata_filepath=f'data/layouts/{dest}/map.bin'))
        register_map(groups, 'gMapGroup_HoennInteriors', dest)
        line = f'\t.include "data/maps/{dest}/scripts.inc"\n'
        if line not in text:
            anchor = '\t.include "data/maps/Hoenn_Route114_FossilManiacsHouse/scripts.inc"'
            assert anchor in text
            text = text.replace(anchor, line+anchor)
    includes.write_bytes(text.encode())
    write(MAPS/'map_groups.json', groups)
    write(LAYOUTS/'layouts.json', layouts)


if __name__ == '__main__':
    install()
