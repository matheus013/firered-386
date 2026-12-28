"""Connect Mahogany's existing shop and Goldenrod's quiz floor to five HNS rooms."""
import argparse
from pathlib import Path
import struct

from install_johto_gyms import read, write, tileset
from install_johto_pilot import RULES
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import words, behavior_names

MART = 'Johto_MahoganyTown_Mart'
RADIO = 'Johto_GoldenrodCity_RadioTower_3F'


def install(game, hns):
    data = game/'data'
    layouts = read(data/'layouts/layouts.json')
    local = {a['id']: a for a in layouts['layouts'] if 'id' in a}
    refs = {a['id']: a for a in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in a}
    groups = read(data/'maps/map_groups.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    used = set()

    def store(layout, name, blocks, root):
        directory = data/'layouts'/name
        directory.mkdir(exist_ok=True)
        (directory/'border.bin').write_bytes((root/layout['border_filepath']).read_bytes())
        (directory/'map.bin').write_bytes(struct.pack(f'<{len(blocks)}H', *blocks))
        layout.update(blockdata_filepath=f'data/layouts/{name}/map.bin',
                      border_filepath=f'data/layouts/{name}/border.bin')
        if layout['id'] not in local:
            layouts['layouts'].append(layout)

    # Scope stairs to Mahogany. Other marts share LAYOUT_MART.
    shop = read(data/f'maps/{MART}/map.json')
    shop['layout'] = 'LAYOUT_JOHTO_MAHOGANY_TOWN_MART'
    spec = dict(local['LAYOUT_MART'], id=shop['layout'], name=MART+'_Layout')
    blocks = list(words((game/spec['blockdata_filepath']).read_bytes()))
    blocks[56:59] = [0x405, 0x406, 0x3007]
    blocks[67:70] = [0x40d, 0x40e, 0x300f]
    store(spec, MART, blocks, game)
    shop['warp_events'][3:] = [dict(x=3, y=5, elevation=3, dest_map='MAP_JOHTO_ROCKET_HIDEOUT_B1F', dest_warp_id='0')]
    write(data/f'maps/{MART}/map.json',shop)

    # Preserve the quiz and provide independent paths to both isolated studios.
    radio = read(data/f'maps/{RADIO}/map.json')
    spec = local[radio['layout']]
    blocks = list(words((game/spec['blockdata_filepath']).read_bytes()))
    radio['warp_events'][1:] = []
    for y, slot in ((2, '2'), (6, '1')):
        i = y*13+9
        blocks[i:i+3] = [0x301d,0x41e,0x41f]
        blocks[i+13:i+16] = [0x3025,0x3026,0x3027]
        radio['warp_events'].append(dict(x=9,y=y,elevation=3,
                                         dest_map='MAP_JOHTO_GOLDENROD_CITY_RADIO_TOWER_4F',
                                         dest_warp_id=slot))
    blocks[9:12] = [0x684]*3
    blocks[22:25] = [0x428,0x416,0x417]
    blocks[6*13+8] = blocks[7*13+8] = 0x3288
    store(spec, RADIO, blocks, game)
    write(data/f'maps/{RADIO}/map.json',radio)

    for source in ('RocketHideout_B1F','RocketHideout_B2F','RocketHideout_B3F',
                   'GoldenrodCity_RadioTower_4F','GoldenrodCity_RadioTower_5F'):
        area = read(hns/f'data/maps/{source}/map.json')
        name = 'Johto_'+source
        hideout = source.startswith('Rocket')
        spec = dict(refs[area['layout']],id='LAYOUT_JOHTO_'+area['layout'][7:],
                    name=name+'_Layout',primary_tileset='gTileset_JohtoPilotBuilding',
                    secondary_tileset='gTileset_JohtoRadioRocket',border_width=2,border_height=2)
        blocks = list(words((hns/spec['blockdata_filepath']).read_bytes()))
        warps = area['warp_events']
        for w in warps:
            w['dest_map'] = 'MAP_JOHTO_'+w['dest_map'][4:]
        if source == 'RocketHideout_B1F':
            warps[0].update(dest_map=shop['id'],dest_warp_id='3')
            # Remove the HNS scripted return pad, which has no event here.
            pad = warps.pop()
            i = pad['y']*spec['width']+pad['x']
            blocks[i] = blocks[i-1]
        if source.endswith('_4F'):
            warps[1]['dest_warp_id'] = '2'
            warps[2]['dest_warp_id'] = '1'
        used.update((i&1023)-640 for i in blocks if i&1023 >= 640)
        store(spec,name,blocks,hns)
        area.update(id='MAP_JOHTO_'+area['id'][4:],name=name,layout=spec['id'],
                    music='MUS_ROCKET_HIDEOUT' if hideout else 'MUS_OAK_LAB',
                    region_map_section=(shop if hideout else radio)['region_map_section'],
                    object_events=[],bg_events=[],coord_events=[],connections=None,
                    allow_running=True,allow_escaping=False,floor_number=int(source[-2])*(-1 if hideout else 1))
        folder = data/'maps'/name
        if (folder/'map.json').exists():
            current = read(folder/'map.json')
            for field in ('object_events', 'coord_events', 'bg_events'):
                area[field] = current[field]
        write(folder/'map.json',area)
        if not (folder/'scripts.inc').exists():
            (folder/'scripts.inc').write_bytes((name+'_MapScripts::\n\t.byte 0\n').encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    rules = {k:v[0] for k,v in RULES.items()}
    rules.update(MB_UNUSED_9E=0,MB_SECRET_BASE_SPOT_TREE_LEFT=0,MB_INDOOR_ENCOUNTER=0)
    tileset(game,hns,'goldenrod_underground_rocket',used,behavior_names(hns/'include/constants/metatile_behaviors.h'),
            rules=rules,prefix='johto_',label='JohtoRadioRocket')
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
