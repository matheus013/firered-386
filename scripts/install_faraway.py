"""Import the two local Faraway Island maps and connect them to the postgame ferry."""
from install_jagged_pass import DATA, LAYOUTS, MAPS, TILES, convert, read, write, register_map, person
import struct


def install():
    groups = read(MAPS/'map_groups.json')
    layouts = read(LAYOUTS/'layouts.json')
    includes = DATA/'event_scripts.s'
    text = includes.read_bytes().decode()
    for suffix, tiles, width, height, x, y, other, npc in [
        ('Entrance','rustboro',34,46,22,7,'INTERIOR',person('SAILOR',13,39,'Faraway_Return')),
        ('Interior','fortree',29,26,12,19,'ENTRANCE',person('MEW',13,16,'Faraway_Mew')),
    ]:
        name = 'FarawayIsland_'+suffix
        target = 'faraway'+suffix.lower()
        secondary = convert(tiles,target,[name])
        dest = 'Hoenn_'+name
        folder = MAPS/dest
        folder.mkdir(exist_ok=True)
        room = read(MAPS/'Hoenn_MtChimney/map.json')
        code = 'HOENN_FARAWAY_ISLAND_'+suffix.upper()
        if suffix == 'Interior':
            npc['flag'] = 'FLAG_TEMP_1'
        else:
            npc['movement_type'] = 'MOVEMENT_TYPE_FACE_UP'
        room.update(id='MAP_'+code, name=dest, layout='LAYOUT_'+code,
                    music='MUS_VIRIDIAN_FOREST', region_map_section='MAPSEC_SOUTHERN_ISLAND',
                    allow_cycling=False, object_events=[npc], bg_events=[], coord_events=[],
                    connections=None, weather='WEATHER_NONE', allow_escaping=False,
                    warp_events=[dict(x=x+i,y=y,elevation=0,dest_map='MAP_HOENN_FARAWAY_ISLAND_'+other,
                                      dest_warp_id=str(i)) for i in range(2)])
        write(folder/'map.json',room)
        layout = dict(id=room['layout'], name=dest+'_Layout', width=width, height=height,
                      border_width=2,border_height=2,primary_tileset='gTileset_HoennPilotGeneral',
                      secondary_tileset=secondary,border_filepath=f'data/layouts/{dest}/border.bin',
                      blockdata_filepath=f'data/layouts/{dest}/map.bin')
        if not any(l.get('id')==room['layout'] for l in layouts['layouts']):
            layouts['layouts'].append(layout)
        raw=(LAYOUTS/dest/'map.bin').read_bytes()
        attr=TILES/('hoenn_pilot_'+target)/'metatile_attributes.bin'
        attrs=bytearray(attr.read_bytes())
        for i in range(2):
            tile=struct.unpack_from('<H',raw,2*(y*width+x+i))[0]&1023
            assert tile>=640
            attrs[(tile-640)*4]=0x60 if suffix=='Entrance' else 0x65
        attr.write_bytes(attrs)
        register_map(groups,'gMapGroup_HoennInteriors',dest)
        line=f'\t.include "data/maps/{dest}/scripts.inc"\n'
        if line not in text:
            anchor='\t.include "data/maps/Hoenn_SlateportCity_Harbor/scripts.inc"'
            assert anchor in text
            text=text.replace(anchor,line+anchor)
    p=MAPS/'Hoenn_SlateportCity_Harbor/map.json'
    harbor=read(p)
    if not any(o['script']=='Faraway_Board' for o in harbor['object_events']):
        harbor['object_events'].append(person('SAILOR',16,11,'Faraway_Board'))
    write(p,harbor)
    includes.write_bytes(text.encode())
    write(MAPS/'map_groups.json',groups)
    write(LAYOUTS/'layouts.json',layouts)


if __name__ == '__main__':
    install()
