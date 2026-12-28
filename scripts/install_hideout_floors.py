"""Append Emerald hideout floors, keeping both existing entrance slots intact."""
from install_jagged_pass import DATA, SOURCE, LAYOUTS, MAPS, convert, person, read, register_map, write


def install():
    groups = read(MAPS/'map_groups.json')
    layouts = read(LAYOUTS/'layouts.json')
    source = {row['id']: row for row in read(SOURCE/'data/layouts/layouts.json')['layouts'] if 'id' in row}
    includes = DATA/'event_scripts.s'
    text = includes.read_bytes().decode()
    for team, tiles, target in [('Magma', 'lavaridge', 'jagged'), ('Aqua', 'facility', 'aquabase')]:
        floors = sorted(p.name for p in (SOURCE/'data/maps').glob(team+'Hideout_*') if 'Unused' not in p.name)
        name = convert(tiles, target, (['JaggedPass'] if team == 'Magma' else []) + floors)
        entrance = read(MAPS/('Hoenn_'+floors[0])/'map.json')
        for n in floors:
            dest = 'Hoenn_'+n
            folder = MAPS/dest
            folder.mkdir(exist_ok=True)
            m = read(SOURCE/'data/maps'/n/'map.json')
            area = dict(entrance, name=dest, id=m['id'].replace('MAP_', 'MAP_HOENN_'),
                        layout=m['layout'].replace('LAYOUT_', 'LAYOUT_HOENN_'))
            warps = []
            for w in m['warp_events']:
                if 'HIDEOUT' not in w['dest_map']:
                    continue
                # Lilycove uses a single entrance slot in FireRed instead of two.
                index = int(w['dest_warp_id']) - (w['dest_map'] == 'MAP_AQUA_HIDEOUT_1F')
                warps.append(dict(w, dest_map=w['dest_map'].replace('MAP_', 'MAP_HOENN_'),
                                  dest_warp_id=str(index), elevation=0))
            if n == floors[0]:
                warps.insert(0, entrance['warp_events'][0])
            else:
                spec = dict(source[m['layout']], id=area['layout'], name=dest+'_Layout',
                            primary_tileset='gTileset_HoennPilotGeneral', secondary_tileset=name,
                            border_width=2, border_height=2,
                            border_filepath=f'data/layouts/{dest}/border.bin',
                            blockdata_filepath=f'data/layouts/{dest}/map.bin')
                if not any(row.get('id') == spec['id'] for row in layouts['layouts']):
                    layouts['layouts'].append(spec)
                register_map(groups, 'gMapGroup_HoennInteriors', dest)
                area['object_events'] = []
                if n == 'MagmaHideout_4F':
                    area['object_events'] = [person('SCIENTIST', 12, 21, 'Magma_Valve')]
                if n == 'AquaHideout_B2F':
                    area['object_events'] = [person('SAILOR', 25, 19, 'Aqua_Dock')]
                line = f'\t.include "data/maps/{dest}/scripts.inc"\n'
                if line not in text:
                    anchor = f'\t.include "data/maps/Hoenn_{floors[0]}/scripts.inc"\n'
                    assert anchor in text
                    text = text.replace(anchor,anchor+line)
                script = folder/'scripts.inc'
                if not script.exists():
                    script.write_bytes(f'{dest}_MapScripts::\n\t.byte 0\n'.encode())
            area['warp_events'] = warps
            write(folder/'map.json', area)
    includes.write_bytes(text.encode())
    write(LAYOUTS/'layouts.json', layouts)
    write(MAPS/'map_groups.json', groups)


if __name__ == '__main__':
    install()
