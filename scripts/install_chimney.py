"""Install the Mt. Chimney summit with its two station doors."""
from pathlib import Path
import struct

from install_union_cave import read, write
from region_groups import register_map
from hoenn_public import person

GAME = Path('games/super-fire-red')
SOURCE = Path('../map-references/pokeemerald')
NAME = 'Hoenn_MtChimney'


def register():
    data = GAME/'data'
    layouts = read(data/'layouts/layouts.json')
    groups = read(data/'maps/map_groups.json')
    layout = dict(id='LAYOUT_HOENN_MT_CHIMNEY', name=NAME+'_Layout', width=40, height=47,
                  border_width=2, border_height=2, primary_tileset='gTileset_HoennPilotGeneral',
                  secondary_tileset='gTileset_HoennChimney', border_filepath=f'data/layouts/{NAME}/border.bin',
                  blockdata_filepath=f'data/layouts/{NAME}/map.bin')
    if not any(row.get('id') == layout['id'] for row in layouts['layouts']):
        layouts['layouts'].append(layout)
    register_map(groups,'gMapGroup_HoennInteriors',NAME)
    write(data/'layouts/layouts.json',layouts)
    write(data/'maps/map_groups.json',groups)
    scripts = data/'event_scripts.s'
    text = scripts.read_bytes().decode()
    line = f'\t.include "data/maps/{NAME}/scripts.inc"\n'
    anchor = '\t.include "data/maps/Hoenn_SeafloorCavern_Room9/scripts.inc"\n'
    if line not in text:
        assert anchor in text
        scripts.write_bytes(text.replace(anchor,anchor+line).encode())
    area = read(data/'maps/Hoenn_Route112/map.json')
    area.update(id='MAP_HOENN_MT_CHIMNEY',name=NAME,layout=layout['id'],map_type='MAP_TYPE_ROUTE',
                connections=None,object_events=[],coord_events=[],bg_events=[],region_map_section='MAPSEC_MT_CHIMNEY',show_map_name=True,
                warp_events=[dict(x=17+i,y=36,elevation=0,dest_map='MAP_HOENN_MT_CHIMNEY_CABLE_CAR_STATION',
                                  dest_warp_id=str(i)) for i in range(2)])
    area['object_events'] = [person('SCIENTIST',13,6,'Chimney_Researcher')]
    write(data/'maps'/NAME/'map.json',area)
    site = data/'maps/Hoenn_SeafloorCavern_Room9/map.json'
    cavern = read(site)
    if not any(obj['script'] == 'Seafloor_Engineer' for obj in cavern['object_events']):
        cavern['object_events'].append(person('SCIENTIST_F',18,42,'Seafloor_Engineer'))
    write(site,cavern)


def convert():
    import sys
    import subprocess
    import tempfile
    target = GAME/'data/tilesets/secondary/hoenn_chimney'
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp)/'report.json'
        subprocess.run([sys.executable, '-B', 'scripts/convert_hoenn_tilesets.py',
                        '--source', SOURCE, '--secondary', 'lavaridge', '--primary-out', Path(tmp)/'general',
                        '--secondary-out', target, '--report', report, '--compact-used', '--maps', 'MtChimney'],check=True)
        order = read(report)['metatile_order']
    for f in ['headers','graphics','metatiles']:
        p=GAME/'src/data/tilesets'/(f+'.h')
        s=p.read_bytes().decode()
        if 'HoennChimney' in s:
            continue
        if f == 'metatiles':
            block='\n'.join(line for line in s.splitlines() if 'HoennPilotLavaridge[' in line)
        else:
            block=next(b for b in s.split('\n\n') if 'HoennPilotLavaridge[' in b or 'gTileset_HoennPilotLavaridge =' in b)
            block=block[block.index('const '):]
        block=block.replace('HoennPilotLavaridge','HoennChimney').replace('hoenn_pilot_lavaridge','hoenn_chimney')
        p.write_bytes((s.rstrip()+'\n\n'+block+'\n').encode())
    folder=GAME/'data/layouts'/NAME
    folder.mkdir(parents=True,exist_ok=True)
    for name in ['map.bin','border.bin']:
        src=(SOURCE/'data/layouts/MtChimney'/name).read_bytes()
        values=[v if v&1023<512 else (v&0xfc00)|(640+order.index((v&1023)-512)) for v, in struct.iter_unpack('<H',src)]
        (folder/name).write_bytes(struct.pack(f'<{len(values)}H',*values))
    attrs=(SOURCE/'data/tilesets/secondary/lavaridge/metatile_attributes.bin').read_bytes()
    result=[]
    for i in order:
        attr=struct.unpack_from('<H',attrs,i*2)[0]
        # Keep the station cave doors. Jagged Pass is not connected yet.
        behavior={0:0, 8:0, 12:0, 96:0x60, 101:0}[attr&255]
        result.append((attr>>12)<<29|behavior)
    (target/'metatile_attributes.bin').write_bytes(struct.pack(f'<{len(result)}I',*result))


if __name__ == '__main__':
    convert()
    register()
