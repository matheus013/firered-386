"""Install Johto's optional homes, reusing the project's furnished interiors."""
import argparse
import json
if __package__:
    from .region_groups import register_map, JOHTO_ROOMS
else:
    from region_groups import register_map, JOHTO_ROOMS
from pathlib import Path

# Quest scripts are maintained in data/maps. Restore them from the source
# tree when installing into another build. Only use the generic dialogue
# to bootstrap a missing script.
QUEST_HOMES = {'Johto_AzaleaTown_House1', 'Johto_CianwoodCity_House2', 'Johto_EcruteakCity_House1'}


def install_dialogue(path, name, tip, note):
    if name in QUEST_HOMES:
        if path.exists() and path.read_bytes().decode().splitlines() != dialogue(name, tip, note).splitlines():
            return
        source = Path(__file__).resolve().parents[1] / 'games/super-fire-red/data/maps' / name / 'scripts.inc'
        if source.exists():
            path.write_bytes(source.read_bytes())
            return
    path.write_bytes(dialogue(name, tip, note).encode())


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
    ('VioletCity', 29, 47, 'House1', 'NewBarkTown_House1', 'OLD_WOMAN',
     r'I rest on ROUTE 32. There is a\nPOKéMON CENTER south of here.',
     r'Road sign sketch\nWest to ROUTE 36, east to 31.'),
    ('VioletCity', 6, 32, 'House2', 'NewBarkTown_House2', 'YOUNGSTER',
     r'My first stop was DARK CAVE.\nI entered from ROUTE 31.',
     r'Field notes\nREPEL keeps weaker foes away.'),
    ('AzaleaTown', 38, 23, 'House1', 'Route30_MrPokemonsHouse', 'HIKER',
     r'The west gate leads to ILEX\nFOREST. I pack ANTIDOTEs.',
     r'Trail guide\nHead east for UNION CAVE.'),
    ('EcruteakCity', 19, 40, 'House1', 'Route30_MrPokemonsHouse', 'OLD_MAN_1',
     r'I walked to OLIVINE by taking\nROUTE 38 west, then 39 south.',
     r'Travel log\nROUTE 42 leads to MAHOGANY.'),
    ('EcruteakCity', 28, 47, 'House2', 'NewBarkTown_House2', 'WOMAN_2',
     r'Take ROUTE 37 south and turn\neast on 36 for VIOLET CITY.',
     r'An old battle chart\nNormal moves miss Ghosts.'),
    ('OlivineCity', 27, 24, 'House1', 'NewBarkTown_House2', 'SAILOR',
     r'Bound for CIANWOOD? Sail south\non ROUTE 40, then west on 41.',
     r'Sea chart\nThe coast is west of OLIVINE.'),
    ('OlivineCity', 31, 24, 'House2', 'NewBarkTown_House1', 'WOMAN_1',
     r'I bring SUPER REPELS for the\ncrossing. The MART sells them.',
     r'Shopping list\nSUPER REPEL and FULL HEAL.'),
    ('OlivineCity', 19, 36, 'House3', 'Route30_MrPokemonsHouse', 'BOY',
     r'I dream of sailing home to KANTO.\nMy ferry leaves from NEW BARK.',
     r'A postcard from KANTO\nVERMILION CITY at sunset.'),
    ('GoldenrodCity', 29, 13, 'House1', 'Route30_MrPokemonsHouse', 'WOMAN_3',
     r'Going to AZALEA? Follow ROUTE 34\nsouth through ILEX FOREST.',
     r'A city directory\nThe north gate leads to ROUTE 35.'),
    ('GoldenrodCity', 48, 15, 'House2', 'NewBarkTown_House1', 'SCIENTIST',
     r'I check the coach before I train.\nGreen means a stat gets a boost.',
     r'Training chart\nRed marks the stat lowered.'),
    ('GoldenrodCity', 46, 28, 'House3', 'NewBarkTown_House2', 'LITTLE_GIRL',
     r'My first partner knows PROTECT.\nIt helps in double battles!',
     r'Battle lesson\nPROTECT can block allied moves.'),
    ('MahoganyTown', 27, 10, 'House1', 'NewBarkTown_House1', 'OLD_MAN_1',
     r'The lake is north on ROUTE 43.\nI go there to watch the ripples.',
     r'Road atlas\nROUTE 44 runs east to ICE PATH.'),
    ('BlackthornCity', 21, 39, 'House1', 'NewBarkTown_House2', 'HIKER',
     r'I hike south on ROUTE 45, then\nturn west for ROUTE 46.',
     r'Trail map\nROUTE 46 ends at ROUTE 29.'),
    ('BlackthornCity', 36, 41, 'House2', 'Route30_MrPokemonsHouse', 'LASS',
     r'I use Fairy moves when I face\na Dragon. My brother prefers Ice.',
     r'Type notes\nDragons resist Fire and Water.'),
    ('BlackthornCity', 10, 49, 'House3', 'NewBarkTown_House1', 'WOMAN_1',
     r'West of town lies ICE PATH.\nI stock up at our MART first.',
     r'Packing list\nFULL HEAL, POTION, REPEL.'),
    ('CianwoodCity', 11, 25, 'House1', 'Route30_MrPokemonsHouse', 'SAILOR',
     r'To reach OLIVINE, head east on\nROUTE 41, then north on 40.',
     r'Chart of the crossing\nROUTE 40 hugs the mainland.'),
    ('CianwoodCity', 23, 39, 'House2', 'NewBarkTown_House2', 'OLD_WOMAN',
     r'The shop sells FULL HEAL.\nIt cures poison but restores no HP.',
     r'A faded label\nPOTION restores HP.'),
    ('CianwoodCity', 24, 45, 'House3', 'NewBarkTown_House1', 'YOUNGSTER',
     r'The coach at the POKéMON CENTER\ncan help train your team.',
     r'Coach notes\nUse L for zero and R for MAX.'),
)


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_bytes((json.dumps(value, indent=2) + '\n').encode())


def dialogue(name, tip, note):
    branch = ''
    extra = ''
    if name == 'Johto_CherrygroveCity_House3':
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
        install_dialogue(maps/name/'scripts.inc', name, tip, note)
        register_map(groups, JOHTO_ROOMS, name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor,anchor+include,1)
    write(maps/'map_groups.json',groups)
    (maps.parent/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    main()
