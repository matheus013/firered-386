"""Install the three two-room ruins from local Emerald data."""
from install_jagged_pass import DATA, LAYOUTS, MAPS, TILES, convert, read, write, register_map
import struct

SITES = [
    ('DesertRuins', 'DESERT_RUINS', 111, 29, 87, 'REGIROCK', 'C'),
    ('IslandCave', 'ISLAND_CAVE', 105, 9, 20, 'REGICE', 'D'),
    ('AncientTomb', 'ANCIENT_TOMB', 120, 7, 55, 'REGISTEEL', 'E'),
]


def install():
    secondary = convert('cave','ruins',[s[0] for s in SITES])
    attrs = TILES/'hoenn_pilot_ruins/metatile_attributes.bin'
    raw = bytearray(attrs.read_bytes())
    groups = read(MAPS/'map_groups.json')
    layouts = read(LAYOUTS/'layouts.json')
    inc = DATA/'event_scripts.s'
    text = inc.read_bytes().decode()
    for name, section, route, x, y, species, suffix in SITES:
        dest = 'Hoenn_' + name
        room = 'MAP_HOENN_' + section
        road = MAPS/f'Hoenn_Route{route}/map.json'
        area = read(road)
        entry = dict(x=x,y=y,elevation=0,dest_map=room,dest_warp_id='0')
        doors = area['warp_events']
        if entry not in doors:
            doors.append(entry)
        write(road,area)
        rawmap = LAYOUTS/f'Hoenn_Route{route}/map.bin'
        tiles = bytearray(rawmap.read_bytes())
        struct.pack_into('<H',tiles,2*((y-1)*40+x),0x49F)
        rawmap.write_bytes(tiles)
        folder = MAPS/dest
        folder.mkdir(exist_ok=True)
        cave = read(MAPS/'Hoenn_GraniteCave_StevensRoom/map.json')
        stone = read(MAPS/'Hoenn_CaveOfOrigin_B1F/map.json')['object_events'][0]
        stone.update(x=8,y=7,script='Regi_'+species,flag='FLAG_0x8F'+suffix)
        cave.update(id=room,name=dest,layout='LAYOUT_HOENN_'+section,region_map_section='MAPSEC_'+section,
                    allow_cycling=False, object_events=[stone],bg_events=[],coord_events=[],warp_events=[
                        dict(x=8,y=29,elevation=3,dest_map=area['id'],dest_warp_id=str(doors.index(entry))),
                        dict(x=8,y=20,elevation=0,dest_map=room,dest_warp_id='2'),
                        dict(x=8,y=11,elevation=3,dest_map=room,dest_warp_id='1')])
        write(folder/'map.json',cave)
        layout = dict(id=cave['layout'],name=dest+'_Layout',width=17,height=33,border_width=2,border_height=2,
                      primary_tileset='gTileset_HoennPilotGeneral',secondary_tileset=secondary,
                      border_filepath=f'data/layouts/{dest}/border.bin',blockdata_filepath=f'data/layouts/{dest}/map.bin')
        if not any(l.get('id') == cave['layout'] for l in layouts['layouts']):
            layouts['layouts'].append(layout)
        tiles = (LAYOUTS/dest/'map.bin').read_bytes()
        for row, behavior in [(29,0x65),(20,0x60),(11,0x65)]:
            tile = struct.unpack_from('<H',tiles,2*(row*17+8))[0]&1023
            assert tile >= 640
            raw[(tile-640)*4] = behavior
        register_map(groups,'gMapGroup_HoennInteriors',dest)
        line = f'\t.include "data/maps/{dest}/scripts.inc"\n'
        if line not in text:
            anchor = '\t.include "data/maps/Hoenn_GraniteCave_1F/scripts.inc"'
            assert anchor in text
            text = text.replace(anchor,line+anchor)
    attrs.write_bytes(raw)
    inc.write_bytes(text.encode())
    write(MAPS/'map_groups.json',groups)
    write(LAYOUTS/'layouts.json',layouts)


if __name__ == '__main__':
    install()
