"""Restore the inland Route 103 cave and the Surf entrance on Route 120."""
from install_jagged_pass import DATA, LAYOUTS, MAPS, TILES, convert, read, write, register_map
import struct

# The unused second Meteor Falls slot avoids sharing Kanto Altering Cave's encounter.
SITES = [
    ('AlteringCave', 'ALTERING_CAVE', 'METEOR_FALLS2', 103, 45, 6, 32, 24, 18, 22),
    ('ScorchedSlab', 'SCORCHED_SLAB', 'SCORCHED_SLAB', 120, 19, 23, 15, 20, 7, 16),
]


def install():
    tileset = convert('cave', 'slab', [s[0] for s in SITES])
    attrs = TILES/'hoenn_pilot_slab/metatile_attributes.bin'
    raw = bytearray(attrs.read_bytes())
    groups = read(MAPS/'map_groups.json')
    layouts = read(LAYOUTS/'layouts.json')
    includes = DATA/'event_scripts.s'
    text = includes.read_bytes().decode()
    for name, code, section, route, x, y, width, height, rx, ry in SITES:
        dest = 'Hoenn_' + name
        room = 'MAP_HOENN_' + code
        road = MAPS/f'Hoenn_Route{route}/map.json'
        area = read(road)
        entry = dict(x=x, y=y, elevation=0, dest_map=room, dest_warp_id='0')
        doors = area['warp_events']
        if entry not in doors:
            doors.append(entry)
        write(road, area)
        if route == 103:
            path = LAYOUTS/'Hoenn_Route103/map.bin'
            blocks = bytearray(path.read_bytes())
            struct.pack_into('<H', blocks, 2*((y-1)*80+x), 0x49F)
            struct.pack_into('<H', blocks, 2*(y*80+x), 0xA7)
            path.write_bytes(blocks)
        else:
            path = TILES/'hoenn_pilot_fortree/metatile_attributes.bin'
            data = bytearray(path.read_bytes())
            data[(0x32F-640)*4] = 0x1A
            path.write_bytes(data)
        folder = MAPS/dest
        folder.mkdir(exist_ok=True)
        cave = read(MAPS/'Hoenn_GraniteCave_StevensRoom/map.json')
        cave.update(id=room, name=dest, layout='LAYOUT_HOENN_'+code, region_map_section='MAPSEC_'+section,
                    allow_cycling=False, object_events=[], bg_events=[], coord_events=[], warp_events=[
                        dict(x=rx, y=ry, elevation=0, dest_map=area['id'], dest_warp_id=str(doors.index(entry)))])
        write(folder/'map.json', cave)
        layout = dict(id=cave['layout'], name=dest+'_Layout', width=width, height=height,
                      border_width=2, border_height=2, primary_tileset='gTileset_HoennPilotGeneral',
                      secondary_tileset=tileset, border_filepath=f'data/layouts/{dest}/border.bin',
                      blockdata_filepath=f'data/layouts/{dest}/map.bin')
        if not any(l.get('id') == cave['layout'] for l in layouts['layouts']):
            layouts['layouts'].append(layout)
        tiles = (LAYOUTS/dest/'map.bin').read_bytes()
        tile = struct.unpack_from('<H', tiles, 2*(ry*width+rx))[0]&1023
        assert tile >= 640
        raw[(tile-640)*4] = 0x65 if route == 103 else 0x1A
        register_map(groups, 'gMapGroup_HoennInteriors', dest)
        line = f'\t.include "data/maps/{dest}/scripts.inc"\n'
        if line not in text:
            anchor = '\t.include "data/maps/Hoenn_GraniteCave_1F/scripts.inc"'
            assert anchor in text
            text = text.replace(anchor, line+anchor)
        if not (folder/'scripts.inc').exists():
            (folder/'scripts.inc').write_bytes(f'{dest}_MapScripts::\n\t.byte 0\n'.encode())
    attrs.write_bytes(raw)
    includes.write_bytes(text.encode())
    write(MAPS/'map_groups.json', groups)
    write(LAYOUTS/'layouts.json', layouts)


if __name__ == '__main__':
    install()
