"""Append the eight Johto gym interiors from the local HNS_modern reference.

This layer installs geography only. The Ecruteak ridge uses local recovery triggers. No foreign scripts are run.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import json
import shutil
import struct

from install_johto_platforms import install as install_platforms
from install_johto_switches import install as install_switches
from install_mahogany_ice import install as install_ice
from region_groups import JOHTO_ROOMS, register_map
from region_tilesets import behavior_names, convert_attributes, words

GYMS = {
    'VioletCity': 'ecruteak_theater',
    'AzaleaTown': 'azalea_town_gym',
    'GoldenrodCity': 'cafe',
    'EcruteakCity': 'ecruteak_city_gym',
    'OlivineCity': 'ecruteak_theater',
    'CianwoodCity': 'cianwood_city_gym',
    'MahoganyTown': 'sootopolis_gym',
    'BlackthornCity': 'blackthorn_gym',
}

# HNS event-specific behavior is inert until the associated puzzle is installed.
RULES = {
    'MB_NORMAL': 0, 'MB_SOUTH_ARROW_WARP': 0x65, 'MB_SHALLOW_WATER': 0x17,
    'MB_IMPASSABLE_EAST': 0x30, 'MB_IMPASSABLE_WEST': 0x31, 'MB_IMPASSABLE_NORTH': 0x32,
    'MB_IMPASSABLE_SOUTH': 0x33, 'MB_MT_PYRE_HOLE': 0, 'MB_CABLE_BOX_RESULTS_1': 0,
    'MB_ROCK_STAIRS': 0, 'MB_CAVE': 0, 'MB_ICE': 0x23,
}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode())


def symbol(key):
    return 'JohtoGym' + ''.join(word.title() for word in key.split('_'))


def tileset(game, hns, key, used, names, *, rules=RULES, prefix="johto_gym_", label=None):
    label = label or symbol(key)
    src = hns/'data/tilesets/secondary'/key
    folder = prefix + key
    dst = game/'data/tilesets/secondary'/folder
    (dst/'palettes').mkdir(parents=True, exist_ok=True)
    for file in ['tiles.png', 'metatiles.bin', *(f'palettes/{i:02}.pal' for i in range(13))]:
        shutil.copyfile(src/file, dst/file)
    attrs = words((src/'metatile_attributes.bin').read_bytes())
    out = bytearray(len(attrs) * 4)
    for i in used:
        value = attrs[i]
        kind = value & 255
        out[i*4:i*4+4] = convert_attributes(struct.pack('<H', value), {kind: rules[names[kind]]})
        if key == 'ecruteak_city_gym':
            # Keep the dark cover over the path, but below the player and follower.
            out[i*4+3] = (out[i*4+3] & ~0x60) | 0x20
    (dst/'metatile_attributes.bin').write_bytes(out)
    for file in ('graphics.h', 'headers.h', 'metatiles.h'):
        path = game/'src/data/tilesets'/file
        text = path.read_text(encoding='utf8')
        if label in text:
            continue
        start = text.rindex('const ', 0, text.index('JohtoPilotGateStandard'))
        end = text.index('\n', text.index('metatile_attributes.bin', start)) if file == 'metatiles.h' else text.index('};', start) + 2
        template = text[start:end]
        block = template.replace('JohtoPilotGateStandard', label).replace('johto_pilot_gate_standard', folder)
        path.write_bytes((text.rstrip() + '\n\n' + block + '\n').encode())


def ridge(header, gym, blocks):
    # The source also marks four solid railing tiles. Leave those impassable.
    holes = gym['warp_events'][2:]
    assert all(w['dest_map'] == gym['id'] and w['dest_warp_id'] == '1' for w in holes)
    script = header['name'] + '_LostFooting'
    header['coord_events'] = [
        dict(type='trigger', x=w['x'], y=w['y'], elevation=0, var='VAR_TEMP_0',
             var_value='0', script=script)
        for w in holes if not blocks[w['y'] * 17 + w['x']] & 0xc00]
    assert len(header['coord_events']) == 102
    return f'\n{script}::\n\twarp {header["id"]}, 10, 43\n\twaitstate\n\tend\n'


def install(game, hns):
    data = game/'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    source = {l['id']: l for l in read(hns/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    used = defaultdict(set)
    for city, key in GYMS.items():
        ref = 'CianwoodGym' if city == 'CianwoodCity' else city + '_Gym'
        gym = read(hns/f'data/maps/{ref}/map.json')
        old = read(hns/f'data/maps/{city}/map.json')
        town_file = data/f'maps/Johto_{city}/map.json'
        town = read(town_file)
        name = town['name'] + '_Gym'
        mid = town['id'] + '_GYM'
        door, = [w for w in old['warp_events'] if w['dest_map'] == gym['id']]
        entry = dict(door, dest_map=mid, dest_warp_id='0')
        if entry not in town['warp_events']:
            if any((w['x'], w['y']) == (entry['x'], entry['y']) for w in town['warp_events']):
                raise ValueError(f'{city} entrance occupied')
            town['warp_events'].append(entry)
        slot = str(town['warp_events'].index(entry))
        exit_warp, = [w for w in gym['warp_events'] if w['dest_map'] == old['id']]
        layout = source[gym['layout']]
        assert layout['primary_tileset'] == 'gTileset_Johto_Building'
        new = dict(layout, id=mid.replace('MAP_', 'LAYOUT_', 1), name=name+'_Layout',
                   primary_tileset='gTileset_JohtoPilotBuilding', secondary_tileset='gTileset_'+symbol(key),
                   border_width=2, border_height=2)
        for field in ('blockdata_filepath', 'border_filepath'):
            path = hns/layout[field]
            new[field] = f'data/layouts/{name}/{path.name}'
            dest = game/new[field]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
            used[key].update((v & 1023) - 640 for v in words(path.read_bytes()) if (v & 1023) >= 640)
        if not any(l.get('id') == new['id'] for l in layouts['layouts']):
            layouts['layouts'].append(new)
        header = dict(id=mid, name=name, layout=new['id'], music='MUS_GYM',
                      region_map_section=town['region_map_section'], requires_flash=False,
                      weather='WEATHER_NONE', map_type='MAP_TYPE_INDOOR', allow_cycling=False,
                      allow_escaping=False, allow_running=True, show_map_name=False, floor_number=0,
                      battle_scene='MAP_BATTLE_SCENE_NORMAL', connections=None, object_events=[],
                      warp_events=[dict(exit_warp, dest_map=town['id'], dest_warp_id=slot)],
                      coord_events=[], bg_events=[])
        folder = data/'maps'/name
        register_map(groups, JOHTO_ROOMS, name)
        events = f'{name}_MapScripts::\n\t.byte 0\n'
        if city == 'GoldenrodCity':
            # The local switches and guide are authored separately from the source layout.
            authored = Path(__file__).resolve().parents[1]/'games/super-fire-red/data/maps'/name
            local = read(authored/'map.json')
            for field in ('object_events', 'coord_events'):
                header[field] = local[field]
            events = (authored/'scripts.inc').read_bytes().decode('utf8')
        if city == 'EcruteakCity':
            events += ridge(header, gym, words((game/new['blockdata_filepath']).read_bytes()))
        write(folder/'map.json', header)
        write(town_file, town)
        (folder/'scripts.inc').write_bytes(events.encode())
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Johto_' in line][-1]
            scripts = scripts.replace(anchor, anchor + include, 1)
    names = behavior_names(hns/'include/constants/metatile_behaviors.h')
    for key, ids in used.items():
        tileset(game, hns, key, ids, names)
    write(data/'maps/map_groups.json', groups)
    write(data/'layouts/layouts.json', layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())
    install_platforms(game)
    install_ice(game)
    install_switches(game)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--hns', type=Path, required=True)
    args = p.parse_args()
    install(args.game, args.hns)
