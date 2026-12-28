"""Open two regional branches of the existing Route 5 single Pokémon service."""
import argparse
from pathlib import Path
from install_hoenn_houses import GROUP, read, write
from region_groups import JOHTO_ROOMS, register_map

# Use the installed Route 34 door. Its position differs from the source warp.
DOORS = [('Johto_Route34', 33, 31, JOHTO_ROOMS),
         ('Hoenn_Route117', 51, 5, GROUP)]


def install(game):
    data = game / 'data'
    maps = data / 'maps'
    groups = read(maps/'map_groups.json')
    source = (data/'event_scripts.s').read_bytes().decode()
    for road, x, y, group in DOORS:
        outside = read(maps/road/'map.json')
        name = road + '_DayCare'
        room = read(maps/'Route5_PokemonDayCare/map.json')
        room.update(name=name, id=outside['id']+'_DAY_CARE',
                    region_map_section=outside['region_map_section'])
        door = dict(x=x, y=y, elevation=0, dest_map=room['id'], dest_warp_id='0')
        warps = outside['warp_events']
        if door not in warps:
            if any((w['x'], w['y']) == (x, y) for w in warps):
                raise ValueError(f'{road} door in use')
            warps.append(door)
        # Only the central mat uses MB_SOUTH_ARROW_WARP in the shared layout.
        room['warp_events'] = [w for w in room['warp_events'] if w['x'] == 4]
        for warp in room['warp_events']:
            warp.update(dest_map=outside['id'], dest_warp_id=str(warps.index(door)))
        room['object_events'][0]['script'] = name + '_Talk'
        register_map(groups, group, name)
        write(maps/road/'map.json', outside)
        write(maps/name/'map.json', room)
        script = (f'{name}_MapScripts::\n\t.byte 0\n\n{name}_Talk::\n'
                  '\tgoto_if_questlog EventScript_ReleaseEnd\n\tlock\n\tfaceplayer\n'
                  f'\tmsgbox {name}_Text_Link, MSGBOX_DEFAULT\n\tclosemessage\n'
                  '\tgoto Route5_PokemonDayCare_EventScript_DaycareMan\n\n'
                  f'{name}_Text_Link::\n\t.string "We share our DAY CARE service\\nwith ROUTE 5.$"\n')
        (maps/name/'scripts.inc').write_bytes(script.encode())
        line = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in source:
            anchor = next(l for l in source.splitlines(True) if f'data/maps/{road}/scripts.inc' in l)
            source = source.replace(anchor, anchor + line)
    write(maps/'map_groups.json', groups)
    (data/'event_scripts.s').write_bytes(source.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    install(parser.parse_args().game)
