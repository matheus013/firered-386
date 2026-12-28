"""Convert the Jagged Pass descent and the two occupied hideout entrance floors."""
from pathlib import Path
import subprocess
import sys
import struct
import tempfile

from install_chimney import GAME, SOURCE, read, write, register_map, person
from hoenn_public import register

DATA = GAME/'data'
LAYOUTS = DATA/'layouts'
MAPS = DATA/'maps'
TILES = DATA/'tilesets/secondary'
NAMES = ['JaggedPass', 'MagmaHideout_1F', 'AquaHideout_1F']


def convert(secondary, target, names):
    tile = TILES/('hoenn_pilot_'+target)
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp)/'report.json'
        subprocess.run([sys.executable, '-B', 'scripts/convert_hoenn_tilesets.py',
                        '--source', SOURCE, '--secondary', secondary, '--primary-out', Path(tmp)/'general',
                        '--secondary-out', tile, '--report', report, '--compact-used', '--maps', *names],check=True)
        order = read(report)['metatile_order']
    attrs = (SOURCE/'data/tilesets/secondary'/secondary/'metatile_attributes.bin').read_bytes()
    converted = []
    for i in order:
        a = struct.unpack_from('<H',attrs,2*i)[0]
        b = a & 255
        # Stair pairs face each other in both bases. Do not auto-walk on arrival.
        if (target == 'aquabase' and i + 512 in (700, 716)) or (target == 'jagged' and i + 512 == 606):
            b = 0x61
        elif b == 0x6D:
            b = 0x1A  # MB_UNUSED_WATER with a warp event retains Surf
        elif b not in (2,0x15,0x38,0x39,0x3B,0x60,0x64,0x65,0x67):
            b = 0
        converted.append((a>>12)<<29 | b)
    # The south exit on Jagged Pass shares its primary tile with non-warp maps.
    # Duplicate the grass strip here to keep that behavior local.
    if 'JaggedPass' in names:
        primary = DATA/'tilesets/primary/hoenn_pilot'
        metatiles = tile/'metatiles.bin'
        metatiles.write_bytes(metatiles.read_bytes()[:len(order)*16] +
                              (primary/'metatiles.bin').read_bytes()[36*16:37*16])
        converted.append(0x65)
    (tile/'metatile_attributes.bin').write_bytes(struct.pack(f'<{len(converted)}I',*converted))
    for name in names:
        folder = LAYOUTS/('Hoenn_'+name)
        folder.mkdir(parents=True,exist_ok=True)
        for part in ['map.bin','border.bin']:
            src = (SOURCE/'data/layouts'/name/part).read_bytes()
            values = []
            for v, in struct.iter_unpack('<H',src):
                i = v&1023
                if i >= 512:
                    i = 640+order.index(i-512)
                elif name == 'JaggedPass' and i == 36:
                    i = 640+len(order)
                values.append((v&0xfc00)|i)
            (folder/part).write_bytes(struct.pack(f'<{len(values)}H',*values))
    return register(GAME,target)


def install():
    lava = convert('lavaridge','jagged',NAMES[:2])
    aqua = convert('facility','aquabase',NAMES[2:])
    layouts = read(LAYOUTS/'layouts.json')
    groups = read(MAPS/'map_groups.json')
    p = DATA/'event_scripts.s'
    text = p.read_bytes().decode()
    areas = {n:read(MAPS/('Hoenn_'+n)/'map.json') for n in ('MtChimney','Route112','LilycoveCity')}
    for i, (n,sec) in enumerate(zip(NAMES, ['JAGGED_PASS','JAGGED_PASS2','AQUA_HIDEOUT_OLD'])):
        name = 'Hoenn_'+n
        m = read(SOURCE/'data/maps'/n/'map.json')
        lid = m['layout'].replace('LAYOUT_', 'LAYOUT_HOENN_')
        spec = next(l for l in read(SOURCE/'data/layouts/layouts.json')['layouts'] if l.get('id') == m['layout'])
        spec.update(id=lid,name=name+'_Layout',primary_tileset='gTileset_HoennPilotGeneral',
                    secondary_tileset=aqua if i==2 else lava,border_width=2,border_height=2,
                    border_filepath=f'data/layouts/{name}/border.bin',blockdata_filepath=f'data/layouts/{name}/map.bin')
        if not any(l.get('id')==lid for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        register_map(groups,'gMapGroup_HoennInteriors' if i else 'gMapGroup_Hoenn',name)
        area = dict(areas['MtChimney'],name=name,id=m['id'].replace('MAP_', 'MAP_HOENN_'),layout=lid,
                    region_map_section='MAPSEC_'+sec,warp_events=[],object_events=[])
        if i:
            area.update(map_type='MAP_TYPE_UNDERGROUND',allow_cycling=False,music='MUS_ROCKET_HIDEOUT',
                        show_map_name=False,object_events=[person('SCIENTIST',13,11,'Aqua_Log') if i==2 else
                                                          person('HIKER',10,22,'Magma_Log')])
        areas[n] = area
        line = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in text:
            anchor = '\t.include "data/maps/Hoenn_MtChimney/scripts.inc"\n'
            text = text.replace(anchor,anchor+line)
    def link(n,x,y,d,u,v):
        a,b = areas[n]['warp_events'],areas[d]['warp_events']
        a.append(dict(x=x,y=y,elevation=0,dest_map=areas[d]['id'],dest_warp_id=str(len(b))))
        b.append(dict(x=u,y=v,elevation=0,dest_map=areas[n]['id'],dest_warp_id=str(len(a)-1)))
    for n in ('MtChimney','Route112','LilycoveCity'):
        areas[n]['warp_events'] = [w for w in areas[n]['warp_events'] if w['dest_map'] not in
                                   [areas[a]['id'] for a in NAMES]]
    for i in range(2):
        link('Route112',6+i,46,'JaggedPass',14+i,40)
    for i in range(2):
        link('MtChimney',20+i,41,'JaggedPass',13+i,5)
    link('JaggedPass',16,18,'MagmaHideout_1F',10,34)
    link('LilycoveCity',70,5,'AquaHideout_1F',13,27)
    for n,m in areas.items():
        write(MAPS/('Hoenn_'+n)/'map.json',m)
    for directory,index,behavior in [('hoenn_chimney',2,0x65),('hoenn_pilot_lilycove',177,0x1A)]:
        attr = TILES/directory/'metatile_attributes.bin'
        data = bytearray(attr.read_bytes())
        data[index*4] = behavior
        attr.write_bytes(data)
    p.write_bytes(text.encode())
    write(LAYOUTS/'layouts.json',layouts)
    write(MAPS/'map_groups.json',groups)
    # The entrance floors and their interiors share compacted tileset IDs.
    # Rebuild them together so rerunning the pass installer preserves stairs.
    if (MAPS/'Hoenn_AquaHideout_B1F/map.json').exists():
        from install_hideout_floors import install as install_floors
        install_floors()


if __name__ == '__main__':
    install()
