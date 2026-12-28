"""Install Johto's first four optional homes, reusing the project's furnished interiors."""
import argparse
import json
from pathlib import Path

# Town, door, house, existing room, resident, dialogue and book text.
HOMES = (
    ('CherrygroveCity', 34, 13, 'House1', 'NewBarkTown_House1', 'OLD_MAN_1',
     r'The pier in NEW BARK TOWN has a\nferry back to VERMILION CITY.',
     r'A worn road map.\nROUTE 29 runs east to NEW BARK.'),
    ('CherrygroveCity', 42, 14, 'House2', 'NewBarkTown_House2', 'WOMAN_3',
     r'Our POKéMON CENTER has a coach.\nAsk about training your EVs!',
     r'Training notes\nUp to 252 EVs per stat, 510 total.'),
    ('CherrygroveCity', 50, 17, 'House3', 'Route30_MrPokemonsHouse', 'FISHER',
     r'My brother fishes west of town.\nSurf over and say hello!',
     r'A note by the window.\nMYSTIC WATER boosts Water moves.'),
    ('Route30', 26, 39, 'House', 'NewBarkTown_House1', 'HIKER',
     r'Mr. Pokémon lives farther north.\nHe can check your friendship.',
     r'A page from a hiking guide.\nTake ROUTE 31 west to VIOLET CITY.'),
)


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_bytes((json.dumps(value, indent=2) + '\n').encode())


def dialogue(name, resident, tip, note):
    branch = ''
    extra = ''
    if resident == 'FISHER':
        branch = f'\tgoto_if_set FLAG_GOT_JOHTO_MYSTIC_WATER, {name}_AfterGift\n'
        extra = f'''
{name}_AfterGift::
\tmsgbox {name}_Text_AfterGift, MSGBOX_DEFAULT
\trelease
\tend

{name}_Text_AfterGift::
\t.string "So you met my brother! Let a\\nWater attacker hold his gift.$"
'''
    return f'''{name}_MapScripts::
\t.byte 0

{name}_Resident::
\tlock
\tfaceplayer
{branch}\tmsgbox {name}_Text_Tip, MSGBOX_DEFAULT
\trelease
\tend
{extra}
{name}_Read::
\tmsgbox {name}_Text_Note, MSGBOX_SIGN
\tend

{name}_Text_Tip::
\t.string "{tip}$"

{name}_Text_Note::
\t.string "{note}$"
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    maps = parser.parse_args().game/'data/maps'
    groups = read(maps/'map_groups.json')
    group = groups['gMapGroup_Johto']
    scripts = (maps.parent/'event_scripts.s').read_text(encoding='utf8')
    for town,x,y,suffix,room,resident,tip,note in HOMES:
        exterior = maps/f'Johto_{town}/map.json'
        city = read(exterior)
        name = f'Johto_{town}_{suffix}'
        mid = city['id']+'_'+suffix.upper()
        template = read(maps/f'Johto_{room}/map.json')
        exit_mat = template['warp_events'][0]
        doors = city['warp_events']
        door = dict(x=x, y=y, elevation=0, dest_map=mid, dest_warp_id='0')
        if door not in doors:
            if any(w['dest_map']==mid or (w['x'],w['y'])==(x,y) for w in doors):
                raise ValueError(f'{town} has conflicting door for {name}')
            doors.append(door)
        exit_mat.update(dest_map=city['id'], dest_warp_id=str(doors.index(door)))
        host = dict(template['object_events'][0], graphics_id='OBJ_EVENT_GFX_'+resident,
                    x=exit_mat['x'], y=4, movement_type='MOVEMENT_TYPE_FACE_DOWN',
                    movement_range_x=0, movement_range_y=0, script=name+'_Resident')
        for sign in template['bg_events']:
            sign['script'] = name+'_Read'
        template.update(id=mid, name=name, region_map_section=city['region_map_section'],
                        music=city['music'], object_events=[host])
        write(exterior,city)
        (maps/name).mkdir(exist_ok=True)
        write(maps/name/'map.json',template)
        (maps/name/'scripts.inc').write_bytes(dialogue(name,resident,tip,note).encode())
        if name not in group:
            group.append(name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    write(maps/'map_groups.json',groups)
    (maps.parent/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    main()
