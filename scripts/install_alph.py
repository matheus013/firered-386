"""Connect both Union Cave exits and two route gate layouts to the Ruins of Alph."""
import argparse
from pathlib import Path
import shutil
import struct

from install_johto_gyms import read, write, tileset
from install_johto_pilot import TILESETS, RULES
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import behavior_names, convert_attributes, words

CHAMBERS = 'RuinsOfAlph_PuzzleAndRewardChambers'
WORDS = ['RuinsOfAlph_WordsRoom'+str(i) for i in range(1,5)]


def chamber_events(hns, base, header, source, game):
    # Preserve the four main entrances, then compact the paired rear doors.
    # Drops are scripted because each pair of holes shares one landing.
    events = header['name']+'_MapScripts::\n\t.byte 0\n'
    if base == CHAMBERS:
        doors = source['warp_events'][12:20]
        layout = game/f'data/layouts/Johto_{base}/map.bin'
        blocks = bytearray(layout.read_bytes())
        for i,door in enumerate(doors):
            if i % 2 == 0:
                off = 2*(door['y']*26+door['x'])
                assert struct.unpack_from('<H',blocks,off)[0] == 0x687
                struct.pack_into('<H',blocks,off,0x3308)
            header['warp_events'].append(dict(door,dest_map=header['id'],
                dest_warp_id=str(int(door['dest_warp_id'])-8)))
        layout.write_bytes(blocks)
        drops = source['warp_events'][20:]
    else:
        drops = source['warp_events'][:1]
    for i,door in enumerate(drops):
        target = 'RuinsOfAlph_B1F' if base in WORDS else WORDS[int(door['dest_map'][-1])-1]
        dest = read(hns/f'data/maps/{target}/map.json')
        assert door['dest_map'] == dest['id']
        landing = dest['warp_events'][int(door['dest_warp_id'])]
        label = header['name']+'_Drop'+str(i)
        header['coord_events'].append(dict(type='trigger',x=door['x'],y=door['y'],
            elevation=0,var='VAR_TEMP_0',var_value='0',script=label))
        events += (f'\n{label}::\n\tlockall\n\tplayse SE_FALL\n'
                   f'\twarp {johto(dest["id"])}, {landing["x"]}, {landing["y"]}\n'
                   '\twaitstate\n\treleaseall\n\tend\n')
    return events
ROOMS = {'RuinsOfAlph_Outside':10, 'Gate_RuinsOfAlph_Route32':2,
         'Gate_RuinsOfAlph_Route36':2, 'RuinsOfAlph_Lab':1, 'RuinsOfAlph_B1F':1}
ROOMS.update({CHAMBERS:4, **dict.fromkeys(WORDS,0)})
NEW = {'gTileset_RuinsOfAlph_Outside':('ruins_of_alph_outside','JohtoPilotAlphOutside'),
       'gTileset_RuinsOfAlph_B1F':('ruins_of_alph_b1_f','JohtoPilotAlphBasement')}


def johto(name):
    return name.replace('MAP_', 'MAP_JOHTO_', 1)


def append_at_door(target, door):
    warps = target['warp_events']
    if door not in warps:
        if any((w['x'],w['y']) == (door['x'],door['y']) for w in warps):
            raise ValueError(f'{target["id"]} exit occupied at {door}')
        warps.append(door)
    return str(warps.index(door))


def install(game,hns):
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    rules = {k:v[0] for k,v in RULES.items()}
    slots = {}
    for base in ('Route32','Route36','UnionCave_B1F'):
        src = read(hns/f'data/maps/{base}/map.json')
        path = data/f'maps/Johto_{base}/map.json'
        dest = read(path)
        for index,door in enumerate(src['warp_events']):
            if 'RUINS_OF_ALPH' in door['dest_map']:
                slots[src['id'],str(index)] = append_at_door(dest,dict(door,dest_map=johto(door['dest_map'])))
        for edge in src['connections'] or []:
            if edge['map']=='MAP_RUINS_OF_ALPH_OUTSIDE':
                link = dict(edge,map=johto(edge['map']))
                if link not in dest['connections']:
                    dest['connections'].append(link)
        write(path,dest)

    writing = {0x308-640}
    for base,count in ROOMS.items():
        name = 'Johto_'+base
        area = read(hns/f'data/maps/{base}/map.json')
        old = refs[area['layout']]
        lid = old['id'].replace('LAYOUT_','LAYOUT_JOHTO_',1)
        spec = dict(old,id=lid,name=name+'_Layout',border_width=2,border_height=2,
                    primary_tileset='gTileset_'+TILESETS[old['primary_tileset']][0])
        ids = set()
        for field in ('border_filepath','blockdata_filepath'):
            path = hns/old[field]
            spec[field] = f'data/layouts/{name}/{path.name}'
            dst = game/spec[field]
            dst.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(path,dst)
            ids.update(i&1023 for i in words(path.read_bytes()))
        if base=='RuinsOfAlph_Outside':
            _,source,target,_ = TILESETS[old['primary_tileset']]
            attrs = words((hns/'data/tilesets'/source/'metatile_attributes.bin').read_bytes())
            file = data/'tilesets'/target/'metatile_attributes.bin'
            out = bytearray(file.read_bytes())
            for i in sorted(ids):
                if i>=640 or out[i*4:i*4+4] != bytes(4):
                    continue
                kind = attrs[i]&255
                out[i*4:i*4+4] = convert_attributes(struct.pack('<H',attrs[i]),{kind:rules[names[kind]]})
            file.write_bytes(out)
        secondary = old['secondary_tileset']
        if secondary == 'gTileset_RuinsOfAlphWriting':
            label = 'JohtoAlphWriting'
            writing.update(i-640 for i in ids if i>=640)
        elif secondary in NEW:
            key,label = NEW[secondary]
            tileset(game,hns,key,{i-640 for i in ids if i>=640},names,
                    rules=rules,prefix='johto_',label=label)
        else:
            label = TILESETS[secondary][0]
        if base == 'RuinsOfAlph_B1F':
            # Draw the upper edge of each inscription below passing sprites.
            attrs = data/'tilesets/secondary/johto_ruins_of_alph_b1_f/metatile_attributes.bin'
            raw = bytearray(attrs.read_bytes())
            for block in (0x2a1,0x2a5,0x2a6,0x305):
                index = 4*(block-640)+3
                raw[index] = (raw[index] & ~0x60) | 0x20
            attrs.write_bytes(raw)
        spec['secondary_tileset'] = 'gTileset_'+label
        if not any(l.get('id')==lid for l in layouts['layouts']):
            layouts['layouts'].append(spec)
        warps = []
        for w in area['warp_events'][:count]:
            slot = slots.get((w['dest_map'],w['dest_warp_id']),w['dest_warp_id'])
            warps.append(dict(w,dest_map=johto(w['dest_map']),dest_warp_id=slot))
        # Use a neighbouring Johto page marker until Alph has its own map section.
        header = dict(id=johto(area['id']),name=name,layout=lid,music='MUS_ROUTE11',
                      region_map_section='MAPSEC_ROUTE_36' if base.endswith('36') else 'MAPSEC_ROUTE_32',
                      requires_flash=False,weather='WEATHER_NONE',map_type=area['map_type'],
                      allow_cycling=False,allow_escaping=False,allow_running=True,show_map_name=False,
                      floor_number=-1 if base.endswith('B1F') else 0,battle_scene='MAP_BATTLE_SCENE_NORMAL',
                      connections=[dict(e,map=johto(e['map'])) for e in area['connections'] or []] or None,
                      object_events=[],warp_events=warps,coord_events=[],bg_events=[])
        folder = data/'maps'/name
        events = name+'_MapScripts::\n\t.byte 0\n'
        if base == CHAMBERS or base in WORDS:
            events = chamber_events(hns,base,header,area,game)
        write(folder/'map.json',header)
        (folder/'scripts.inc').write_bytes(events.encode())
        register_map(groups,JOHTO_ROOMS,name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    rules['MB_MT_PYRE_HOLE'] = 0
    tileset(game,hns,'ruins_of_alph_writing',writing,names,rules=rules,
            prefix='johto_',label='JohtoAlphWriting')
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    parser.add_argument('--hns',type=Path,default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game,args.hns)
