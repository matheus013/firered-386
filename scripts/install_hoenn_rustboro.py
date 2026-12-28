"""Append Rustboro's apartments and school from the local reference, retaining warp IDs."""
import argparse
from pathlib import Path
import struct

from install_hoenn_houses import BEHAVIORS, GROUP, install_tiles, read, words, write

BUILDINGS = (
    ('generic_building', 'apartments', ('Flat1_1F', 'Flat1_2F', 'Flat2_1F', 'Flat2_2F', 'Flat2_3F')),
    ('pokemon_school', 'school', ('PokemonSchool',)),
)
RESIDENTS = {
    'Flat1_1F': ('MAN', 9, 4, 'The lab at DEVON checks how\nclose you are to your partner.'),
    'Flat1_2F': ('WOMAN_1', 4, 6, 'In VERDANTURF, a woman can\ncheck your friendship, too.'),
    'Flat2_1F': ('OLD_MAN_1', 8, 4, 'In FALLARBOR, bring a BIG\nMUSHROOM to relearn a move.'),
    'Flat2_2F': ('YOUNGSTER', 7, 3, 'Need a new nickname? Visit\nthe NAME RATER in SLATEPORT.'),
    'Flat2_3F': ('SCIENTIST', 7, 3, 'With 510 EVs, your lead can get\nan Effort Ribbon at DEVON.'),
}
LESSONS = {
    'Quiz': 'Can EARTHQUAKE hit your own\npartner in a Double Battle?',
    'Yes': 'Right! A partner can use\nPROTECT to avoid the hit.',
    'No': 'It can! A partner with LEVITATE\ncan avoid EARTHQUAKE.',
    'Board': 'A physical move uses Attack.\nA special move uses Sp. Atk.',
    'Notes': 'A Pokémon can train up to 252\nEVs in one stat, 510 in total.',
    'Student': 'In LILYCOVE, the MOVE DELETER\ncan help you forget a move.',
}


def person(sprite, x, y, script):
    return dict(type='object', graphics_id='OBJ_EVENT_GFX_'+sprite, x=x, y=y, elevation=3,
                movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
                trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0',
                script=script, flag='0')


def activities(key, area):
    name = area['name']
    lines = [name+'_MapScripts::', '\t.byte 0', '']
    if key in RESIDENTS:
        sprite,x,y,tip = RESIDENTS[key]
        area['object_events'] = [person(sprite, x, y, name+'_Resident')]
        lines.extend([name+'_Resident::', f'\tmsgbox {name}_Text_Tip, MSGBOX_NPC', '\tend', ''])
        texts = {'Tip':tip}
    else:
        area['object_events'] = [person('WOMAN_2', 8, 3, name+'_Teacher'),
                                 person('YOUNGSTER', 8, 6, name+'_Student')]
        lines.extend([name+'_Teacher::', '\tlock', '\tfaceplayer',
                      f'\tmsgbox {name}_Text_Quiz, MSGBOX_YESNO',
                      f'\tgoto_if_eq VAR_RESULT, YES, {name}_Correct',
                      f'\tmsgbox {name}_Text_No, MSGBOX_DEFAULT', '\trelease', '\tend', '',
                      name+'_Correct::', f'\tmsgbox {name}_Text_Yes, MSGBOX_DEFAULT', '\trelease', '\tend', '',
                      name+'_Student::', f'\tmsgbox {name}_Text_Student, MSGBOX_NPC', '\tend', ''])
        for lesson, spots in [('Board',[(x,2) for x in range(4,8)]), ('Notes',[(3,5)])]:
            label = name+'_'+lesson
            for x,y in spots:
                area['bg_events'].append(dict(type='sign',x=x,y=y,elevation=0,
                    player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',script=label))
            lines.extend([label+'::', f'\tmsgbox {name}_Text_{lesson}, MSGBOX_SIGN', '\tend', ''])
        texts = LESSONS
    for suffix,text in texts.items():
        caption = text.replace('\n','\\n')
        lines.extend([f'{name}_Text_{suffix}::',f'\t.string "{caption}$"',''])
    return '\n'.join(lines)


def register(game, target):
    symbol = 'HoennPilot'+target.title()
    for file in ('graphics.h','metatiles.h','headers.h'):
        p = game/'src/data/tilesets'/file
        source = p.read_text(encoding='utf8')
        if symbol in source:
            continue
        start = source.rindex('const ',0,source.index('HoennPilotLab'))
        template = source[start:source.index('\n\n',start)]
        block = template.replace('HoennPilotLab',symbol).replace('hoenn_pilot_lab','hoenn_pilot_'+target)
        p.write_bytes((source.rstrip()+'\n\n'+block+'\n').encode())
    return 'gTileset_'+symbol


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    args = parser.parse_args()
    game, source = args.game,args.source
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    ref = {l['id']:l for l in read(source/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    town = read(data/'maps/Hoenn_RustboroCity/map.json')
    old = read(source/'data/maps/RustboroCity/map.json')
    for secondary,target,keys in BUILDINGS:
        rooms = {key:read(source/f'data/maps/RustboroCity_{key}/map.json') for key in keys}
        fields = ('blockdata_filepath','border_filepath')
        used = {v&1023 for h in rooms.values() for k in fields
                for v in words((source/ref[h['layout']][k]).read_bytes())}
        remap = install_tiles(game,source,used,secondary=secondary,target_name=target,
                              behaviors=dict(BEHAVIORS,MB_NON_ANIMATED_DOOR=0x60))
        symbol = register(game,target)
        for key,h in rooms.items():
            l = ref[h['layout']]
            name = 'Hoenn_'+h['name']
            lid = l['id'].replace('LAYOUT_', 'LAYOUT_HOENN_',1)
            layout = dict(id=lid,name=name+'_Layout',width=l['width'],height=l['height'],
                          border_width=2,border_height=2,primary_tileset='gTileset_HoennPilotBuilding',
                          secondary_tileset=symbol)
            for field in fields:
                layout[field] = f'data/layouts/{name}/'+Path(l[field]).name
                dest = game/layout[field]
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_bytes(b''.join(struct.pack('<H',(v&0xfc00)|remap.get(v&1023,v&1023))
                                          for v in words((source/l[field]).read_bytes())))
            if not any(e.get('id') == lid for e in layouts['layouts']):
                layouts['layouts'].append(layout)
            area = dict(h,id=h['id'].replace('MAP_','MAP_HOENN_',1),name=name,layout=lid,
                        music='MUS_PALLET',weather='WEATHER_NONE',battle_scene='MAP_BATTLE_SCENE_NORMAL',
                        floor_number=int(key[-2]) if key.startswith('Flat') else 0,
                        object_events=[],coord_events=[],bg_events=[],warp_events=[])
            for warp in h['warp_events']:
                slot = warp['dest_warp_id']
                if warp['dest_map'] == old['id']:
                    door = old['warp_events'][int(slot)]
                    assert door['dest_map'] == h['id']
                    entry = dict(door,dest_map=area['id'])
                    if entry not in town['warp_events']:
                        if any((e['x'],e['y'])==(door['x'],door['y']) for e in town['warp_events']):
                            raise ValueError(f'{key}: door already occupied')
                        town['warp_events'].append(entry)
                    slot = str(town['warp_events'].index(entry))
                area['warp_events'].append(dict(warp,dest_map=warp['dest_map'].replace('MAP_','MAP_HOENN_',1),
                                                dest_warp_id=slot))
            folder = data/'maps'/name
            content = activities(key,area)
            write(folder/'map.json',area)
            (folder/'scripts.inc').write_bytes(content.encode())
            if name not in groups[GROUP]:
                groups[GROUP].append(name)
            include = f'\t.include "data/maps/{name}/scripts.inc"\n'
            if include not in scripts:
                anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
                scripts = scripts.replace(anchor,anchor+include,1)
    write(data/'maps/Hoenn_RustboroCity/map.json',town)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    main()
