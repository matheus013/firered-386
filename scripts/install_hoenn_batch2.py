"""Install the second Hoenn geography batch: Route 104, Petalburg Woods and Rustboro City. Idempotent.

Run after scripts/convert_hoenn_tilesets.py (General + Rustboro; also fills every General/Petalburg
metatile) and scripts/prepare_region_pilot.py --maps Route104 PetalburgWoods RustboroCity
--out .build/region-pilots/hoenn-batch2. The three maps use Emerald's General + Rustboro pair, installed
as gTileset_HoennPilotGeneral + gTileset_HoennPilotRustboro.

Warps between installed maps (Route 104 <-> Petalburg Woods) are kept and renumbered; Rustboro's Pokemon
Center and Mart lead to FireRed's own layouts (nurse with respawn, clerk with Emerald's expanded list).
Installed interiors keep their exterior warp indices. Other doors stay closed. Connections of every installed Hoenn exterior are recomputed from the Emerald headers, so
Petalburg City gains its west link to Route 104.
"""
import argparse
import json
if __package__:
    from .region_groups import register_map, group_family
else:
    from region_groups import register_map, group_family
from pathlib import Path
import re
import shutil
import struct

if __package__:
    from .region_staff import staff_for_interior
    from .hoenn_doors import preserve_interior_warps
else:
    from region_staff import staff_for_interior
    from hoenn_doors import preserve_interior_warps

GROUP = 'gMapGroup_Hoenn'
BATCHES = {
    # batch: (exteriors {Emerald map: (music, secondary tileset)}, towns {town: (doors, heal cell, world map flag slot)},
    #         section names)
    2: ({'Route104': ('MUS_ROUTE24', 'gTileset_HoennPilotRustboro'),
         'PetalburgWoods': ('MUS_VIRIDIAN_FOREST', 'gTileset_HoennPilotRustboro'),
         'RustboroCity': ('MUS_VERMILLION', 'gTileset_HoennPilotRustboro')},
        {'RustboroCity': ({(16, 38): 'PokemonCenter_1F', (16, 45): 'Mart'}, (16, 39), 'FLAG_0x8CB')},
        {'MAPSEC_ROUTE_104': 'ROUTE 104', 'MAPSEC_PETALBURG_WOODS': 'PETALBURG WOODS', 'MAPSEC_RUSTBORO_CITY': 'RUSTBORO CITY'}),
    # Batch 3: Route 116 east of Rustboro, Rusturf Tunnel (open, as after the story) and Verdanturf Town.
    3: ({'Route116': ('MUS_ROUTE24', 'gTileset_HoennPilotRustboro'),
         'RusturfTunnel': ('MUS_VIRIDIAN_FOREST', 'gTileset_HoennPilotRusturfTunnel'),
         'VerdanturfTown': ('MUS_PALLET', 'gTileset_HoennPilotMauville', 'mauville')},  # compacted metatiles
        {'VerdanturfTown': ({(16, 3): 'PokemonCenter_1F', (12, 3): 'Mart'}, (16, 4), 'FLAG_0x8CD')},
        {'MAPSEC_ROUTE_116': 'ROUTE 116', 'MAPSEC_RUSTURF_TUNNEL': 'RUSTURF TUNNEL', 'MAPSEC_VERDANTURF_TOWN': 'VERDANTURF TOWN'}),
    # Batch 4: Route 117 east of Verdanturf and Mauville City (Mauville secondary compacted for all three maps).
    4: ({'Route117': ('MUS_ROUTE3', 'gTileset_HoennPilotMauville', 'mauville'),
         'MauvilleCity': ('MUS_CELADON', 'gTileset_HoennPilotMauville', 'mauville')},
        {'MauvilleCity': ({(22, 5): 'PokemonCenter_1F', (23, 14): 'Mart'}, (22, 6), 'FLAG_0x8CF')},
        {'MAPSEC_ROUTE_117': 'ROUTE 117', 'MAPSEC_MAUVILLE_CITY': 'MAUVILLE CITY'}),
    # Batch 5: Route 110 south of Mauville (Mauville secondary, compacted again for four maps) and Slateport City
    # (Slateport secondary compacted to the city). Cycling Road gates, New Mauville and the Trick House stay closed.
    5: ({'Route110': ('MUS_ROUTE11', 'gTileset_HoennPilotMauville', 'mauville'),
         'SlateportCity': ('MUS_VERMILLION', 'gTileset_HoennPilotSlateport', 'slateport')},
        {'SlateportCity': ({(19, 19): 'PokemonCenter_1F', (13, 26): 'Mart'}, (19, 20), 'FLAG_0x8D1')},
        {'MAPSEC_ROUTE_110': 'ROUTE 110', 'MAPSEC_SLATEPORT_CITY': 'SLATEPORT CITY'}),
    # Batch 6: Route 118 east and Route 111 north of Mauville, on a second Mauville copy (the first one is full).
    # Terra Cave, the Winstrate house, the rest stop, Mirage Tower, Desert Ruins and Trainer Hill stay closed.
    6: ({'Route118': ('MUS_ROUTE24', 'gTileset_HoennPilotMauvilleEast', 'mauville_east'),
         'Route111': ('MUS_ROUTE11', 'gTileset_HoennPilotMauvilleEast', 'mauville_east')},
        {},
        {'MAPSEC_ROUTE_118': 'ROUTE 118', 'MAPSEC_ROUTE_111': 'ROUTE 111'}),
    # Batch 7: Route 109, the beach south of Slateport (Slateport secondary compacted again for both maps).
    # The Seashore House stays closed.
    7: ({'Route109': ('MUS_ROUTE24', 'gTileset_HoennPilotSlateport', 'slateport')},
        {},
        {'MAPSEC_ROUTE_109': 'ROUTE 109'}),
    # Batch 8: Route 112 west of Route 111 and Lavaridge Town (Lavaridge secondary compacted to both). The cable
    # car, Fiery Path, Jagged Pass, the Gym, herb shop, house and the hot-spring back door stay closed.
    8: ({'Route112': ('MUS_ROUTE11', 'gTileset_HoennPilotLavaridge', 'lavaridge'),
         'LavaridgeTown': ('MUS_LAVENDER', 'gTileset_HoennPilotLavaridge', 'lavaridge')},
        {'LavaridgeTown': ({(9, 6): 'PokemonCenter_1F', (15, 5): 'Mart'}, (9, 7), 'FLAG_0x8D3')},
        {'MAPSEC_ROUTE_112': 'ROUTE 112', 'MAPSEC_LAVARIDGE_TOWN': 'LAVARIDGE TOWN'}),
    # Batch 9: Route 113 west of Route 111 and Fallarbor Town (Fallarbor secondary; its metatiles fit, only the
    # tiles are limited to the two maps). The glass workshop, Terra Cave, Battle Tent and houses stay closed.
    9: ({'Route113': ('MUS_ROUTE3', 'gTileset_HoennPilotFallarbor'),
         'FallarborTown': ('MUS_PALLET', 'gTileset_HoennPilotFallarbor')},
        {'FallarborTown': ({(14, 7): 'PokemonCenter_1F', (15, 15): 'Mart'}, (14, 8), 'FLAG_0x8D5')},
        {'MAPSEC_ROUTE_113': 'ROUTE 113', 'MAPSEC_FALLARBOR_TOWN': 'FALLARBOR TOWN'}),
    # Batch 10: Route 114 west of Fallarbor and Route 115 north of Rustboro (Fallarbor secondary; the tiles
    # already cover both). Meteor Falls, Terra Cave and the two houses stay closed.
    10: ({'Route114': ('MUS_ROUTE11', 'gTileset_HoennPilotFallarbor'),
          'Route115': ('MUS_ROUTE24', 'gTileset_HoennPilotFallarbor')},
         {},
         {'MAPSEC_ROUTE_114': 'ROUTE 114', 'MAPSEC_ROUTE_115': 'ROUTE 115'}),
    # Batch 11: Route 119 north of Route 118 and Fortree City (Fortree secondary; its metatiles fit, only the tiles
    # are limited). The Weather Institute, the Route 119 house, Fortree's Gym, houses and decoration shop stay closed.
    11: ({'Route119': ('MUS_ROUTE11', 'gTileset_HoennPilotFortree'),
          'FortreeCity': ('MUS_PALLET', 'gTileset_HoennPilotFortree')},
         {'FortreeCity': ({(5, 6): 'PokemonCenter_1F', (4, 14): 'Mart'}, (5, 7), 'FLAG_0x8D6')},
         {'MAPSEC_ROUTE_119': 'ROUTE 119', 'MAPSEC_FORTREE_CITY': 'FORTREE CITY'}),
    # Batch 12: Route 120 east of Fortree (Fortree secondary), Route 121 and Lilycove City (Lilycove secondary; the
    # tiles are limited to Routes 121-123 and Lilycove). Lilycove gets its Pokemon Center only: the Department Store,
    # museum, contest hall, motel, harbor, houses and the Aqua hideout stay closed; so do the Safari Zone, the
    # Ancient Tomb and the Scorched Slab.
    12: ({'Route120': ('MUS_ROUTE11', 'gTileset_HoennPilotFortree'),
          'Route121': ('MUS_ROUTE11', 'gTileset_HoennPilotLilycove'),
          'LilycoveCity': ('MUS_VERMILLION', 'gTileset_HoennPilotLilycove')},
         {'LilycoveCity': ({(24, 14): 'PokemonCenter_1F'}, (24, 15), 'FLAG_0x8D7')},
         {'MAPSEC_ROUTE_120': 'ROUTE 120', 'MAPSEC_ROUTE_121': 'ROUTE 121', 'MAPSEC_LILYCOVE_CITY': 'LILYCOVE CITY'}),
    # Batch 13: Route 122 (the sea around Mt. Pyre) and Route 123 east of Route 118 (Lilycove secondary, whose tiles
    # already cover both). Mt. Pyre and the Berry Master's house stay closed.
    13: ({'Route122': ('MUS_ROUTE24', 'gTileset_HoennPilotLilycove'),
          'Route123': ('MUS_ROUTE24', 'gTileset_HoennPilotLilycove')},
         {},
         {'MAPSEC_ROUTE_122': 'ROUTE 122', 'MAPSEC_ROUTE_123': 'ROUTE 123'}),
    # Batch 14: the sea south of Route 104 (Routes 105 and 106), Dewford Town and Route 107 (Dewford secondary).
    # Dewford has a Pokemon Center only, as in Emerald; the Gym, town hall, houses, Island Cave and Granite Cave
    # stay closed.
    14: ({'Route105': ('MUS_ROUTE24', 'gTileset_HoennPilotDewford'),
          'Route106': ('MUS_ROUTE24', 'gTileset_HoennPilotDewford'),
          'DewfordTown': ('MUS_PALLET', 'gTileset_HoennPilotDewford'),
          'Route107': ('MUS_ROUTE24', 'gTileset_HoennPilotDewford')},
         {'DewfordTown': ({(2, 10): 'PokemonCenter_1F'}, (2, 11), 'FLAG_0x8D8')},
         {'MAPSEC_ROUTE_105': 'ROUTE 105', 'MAPSEC_ROUTE_106': 'ROUTE 106', 'MAPSEC_DEWFORD_TOWN': 'DEWFORD TOWN',
          'MAPSEC_ROUTE_107': 'ROUTE 107'}),
    15: ({'Route108': ('MUS_ROUTE24', 'gTileset_HoennPilotRoute108', 'route108')}, {},
         {'MAPSEC_ROUTE_108': 'ROUTE 108'}),
    17: ({'MossdeepCity': ('MUS_VERMILLION', 'gTileset_HoennPilotMossdeepCity', 'mossdeep_city')},
         {'MossdeepCity': ({(28, 16): 'PokemonCenter_1F', (37, 18): 'Mart'}, (28, 17), 'FLAG_0x8D9')},
         {'MAPSEC_MOSSDEEP_CITY': 'MOSSDEEP CITY'}),
    18: ({'SootopolisCity': ('MUS_LAVENDER', 'gTileset_HoennPilotSootopolis', 'sootopolis'),
          'EverGrandeCity': ('MUS_VERMILLION', 'gTileset_HoennPilotEverGrande', 'ever_grande')},
         {'SootopolisCity': ({(43, 31): 'PokemonCenter_1F', (17, 29): 'Mart'}, (43, 32), 'FLAG_0x8DA'),
          'EverGrandeCity': ({(27, 48): 'PokemonCenter_1F'}, (27, 49), 'FLAG_0x8DB')},
         {'MAPSEC_SOOTOPOLIS_CITY': 'SOOTOPOLIS CITY', 'MAPSEC_EVER_GRANDE_CITY': 'EVER GRANDE CITY'}),
    # Route 130 uses General alone (no secondary blocks, including its border).
    # Keep it on the adjacent Pacifidlog pair to avoid loading an unused Cave set.
    16: ({**{f'Route{i}': ('MUS_ROUTE24', 'gTileset_HoennPilotMossdeep', 'mossdeep')
             for i in range(124, 130)},
          **{f'Route{i}': ('MUS_ROUTE24', 'gTileset_HoennPilotPacifidlog', 'pacifidlog')
             for i in range(130, 135)},
          'PacifidlogTown': ('MUS_PALLET', 'gTileset_HoennPilotPacifidlog', 'pacifidlog')},
         {'PacifidlogTown': ({(8, 15): 'PokemonCenter_1F'}, (8, 16), 'FLAG_0x8DC')},
         {**{f'MAPSEC_ROUTE_{i}': f'ROUTE {i}' for i in range(124, 135)},
          'MAPSEC_PACIFIDLOG_TOWN': 'PACIFIDLOG TOWN'}),
}
# Every Hoenn exterior in the expansion, in install order (connections only link the installed ones).
ALL_EXTERIORS = ['LittlerootTown', 'Route101', 'OldaleTown', 'Route102', 'Route103', 'PetalburgCity',
                 'Route104', 'PetalburgWoods', 'RustboroCity', 'Route116', 'RusturfTunnel', 'VerdanturfTown',
                 'Route117', 'MauvilleCity', 'Route110', 'SlateportCity', 'Route118', 'Route111', 'Route109', 'Route112', 'LavaridgeTown', 'Route113', 'FallarborTown', 'Route114', 'Route115', 'Route119', 'FortreeCity', 'Route120', 'Route121', 'LilycoveCity', 'Route122', 'Route123', 'Route105', 'Route106', 'DewfordTown', 'Route107', 'Route108']
ALL_EXTERIORS.extend(BATCHES[16][0])
ALL_EXTERIORS.extend(BATCHES[17][0])
ALL_EXTERIORS.extend(BATCHES[18][0])
DOORS = [  # metatile, symbol in hoenn_pilot_doors.h (already defined for the Petalburg pair)
    (0x061, 'PokeCenter', 'DOOR_SOUND_SLIDING'), (0x041, 'PokeMart', 'DOOR_SOUND_SLIDING')]


def snake(name):
    return re.sub(r'(?<=[a-z])(?=[A-Z])', '_', name).upper()


def mid(name):
    return 'MAP_HOENN_' + snake(name)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--references', type=Path, required=True)
    p.add_argument('--staged', type=Path, required=True)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--batch', type=int, choices=sorted(BATCHES), default=2)
    a = p.parse_args()
    EXTERIORS, TOWNS, SECTION_NAMES = BATCHES[a.batch]
    INSTALLED = [m for m in ALL_EXTERIORS if m in EXTERIORS or (a.game / 'data/maps' / ('Hoenn_' + m) / 'map.json').exists()]
    g, em = a.game, a.references / 'pokeemerald'
    report = {'maps': {}, 'closed_doors': {}}
    layouts = json.loads((g / 'data/layouts/layouts.json').read_text(encoding='utf-8'))
    groups = json.loads((g / 'data/maps/map_groups.json').read_text(encoding='utf-8'))
    headers = {m: json.loads((em / f'data/maps/{m}/map.json').read_text()) for m in INSTALLED}
    em_ids = {headers[m]['id']: m for m in INSTALLED}
    # The two exterior doors retain the original 1F warp indices.
    if (g / 'data/maps/Hoenn_VictoryRoad_1F/map.json').is_file():
        em_ids['MAP_VICTORY_ROAD_1F'] = 'VictoryRoad_1F'
    if (g / 'data/maps/Hoenn_EverGrandeCity_PokemonLeague_1F/map.json').is_file():
        em_ids['MAP_EVER_GRANDE_CITY_POKEMON_LEAGUE_1F'] = 'EverGrandeCity_PokemonLeague_1F'

    for cave in ('CaveOfOrigin_Entrance', 'SkyPillar_Entrance', 'GraniteCave_1F'):
        if (g / 'data/maps' / ('Hoenn_' + cave) / 'map.json').is_file():
            em_ids['MAP_' + snake(cave)] = cave

    # Warps kept per new exterior: to another installed exterior, or a town door to a FireRed interior.
    kept, renumber = {}, {}
    for src in EXTERIORS:
        doors = TOWNS.get(src, ({},))[0]
        kept[src], renumber[src], closed = [], {}, []
        source_warps = list(enumerate(headers[src]['warp_events']))
        if src == 'SootopolisCity':
            source_warps.sort(key=lambda pair: pair[1]['dest_map'] != 'MAP_CAVE_OF_ORIGIN_ENTRANCE')
        if src == 'EverGrandeCity':
            # Victory Road already uses slots 0 and 1. The League returns to slot 2.
            source_warps.sort(key=lambda pair: 0 if pair[1]['dest_map'] == 'MAP_VICTORY_ROAD_1F' else 1 if 'POKEMON_LEAGUE' in pair[1]['dest_map'] else 2)
        for i, w in source_warps:
            if w['dest_map'] in em_ids or (w['x'], w['y']) in doors:
                renumber[src][i] = len(kept[src])
                kept[src].append(w)
            else:
                closed.append(w['dest_map'])
        report['closed_doors'][src] = closed

    em_layouts = {l['id']: l for l in json.loads((em / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in l}
    for src, (music, secondary, *order_report) in EXTERIORS.items():
        name, lid = 'Hoenn_' + src, 'LAYOUT_HOENN_' + snake(src)
        folder = g / 'data/layouts' / name
        folder.mkdir(parents=True, exist_ok=True)
        em_layout = em_layouts[headers[src]['layout']]
        if src == 'Route131' and 'MAP_SKY_PILLAR_ENTRANCE' in em_ids:
            em_layout = em_layouts['LAYOUT_ROUTE131_SKY_PILLAR']
        if order_report:  # compacted secondary metatiles (convert_hoenn_tilesets.py metatile_order): remap from Emerald
            order = json.loads((a.report.parent / f'hoenn-tilesets-{order_report[0]}.json').read_text(encoding='utf-8'))['metatile_order']
            new_id = {512 + old: 640 + i for i, old in enumerate(order)}
            for field, f in (('blockdata_filepath', 'map.bin'), ('border_filepath', 'border.bin')):
                raw = (em / em_layout[field]).read_bytes()
                out = bytearray()
                for (v,) in struct.iter_unpack('<H', raw):
                    t = v & 1023
                    out += struct.pack('<H', v if t < 512 else (v & 0xFC00) | new_id[t])
                (folder / f).write_bytes(bytes(out))
        else:
            for f in ('map.bin', 'border.bin'):
                shutil.copyfile(a.staged / src / f, folder / f)
        if src == 'LilycoveCity':
            # Join the elevated pier to the sand without changing the artwork.
            path = folder / 'map.bin'
            tiles = bytearray(path.read_bytes())
            offset = 2 * (33 * em_layout['width'] + 35)
            if tiles[offset:offset+2] not in (bytes([2, 80]), bytes([2, 0])):
                raise ValueError('Unexpected Lilycove pier tile')
            tiles[offset+1] = 0
            path.write_bytes(tiles)
        if not any(l.get('id') == lid for l in layouts['layouts']):
            layouts['layouts'].append({'id': lid, 'name': f'{name}_Layout', 'width': em_layout['width'], 'height': em_layout['height'],
                                       'border_width': 2, 'border_height': 2, 'primary_tileset': 'gTileset_HoennPilotGeneral',
                                       'secondary_tileset': secondary, 'border_filepath': f'data/layouts/{name}/border.bin',
                                       'blockdata_filepath': f'data/layouts/{name}/map.bin'})
        h = headers[src]
        doors = TOWNS.get(src, ({},))[0]
        warps = []
        for w in kept[src]:
            if (w['x'], w['y']) in doors:
                dest, dest_id = f'{mid(src)}_{snake(doors[(w["x"], w["y"])])}', '1'  # middle of the doormat
            else:
                target = em_ids[w['dest_map']]
                dest, dest_id = mid(target), str(renumber.get(target, {}).get(int(w['dest_warp_id']), int(w['dest_warp_id'])))
            warps.append({'x': w['x'], 'y': w['y'], 'elevation': w['elevation'], 'dest_map': dest, 'dest_warp_id': dest_id})
        header = {'id': mid(src), 'name': name, 'layout': lid, 'music': music, 'region_map_section': h['region_map_section'],
                  'requires_flash': False, 'weather': h['weather'],
                  'map_type': 'MAP_TYPE_ROUTE' if h['map_type'] == 'MAP_TYPE_OCEAN_ROUTE' else h['map_type'],
                  'allow_cycling': True,
                  'allow_escaping': False, 'allow_running': True, 'show_map_name': True, 'battle_scene': 'MAP_BATTLE_SCENE_NORMAL',
                  'connections': [], 'object_events': [], 'warp_events': warps, 'coord_events': [], 'bg_events': [], 'floor_number': 0}
        mdir = g / 'data/maps' / name
        mdir.mkdir(parents=True, exist_ok=True)
        if (mdir / 'map.json').exists():  # keep events written by install_pilot_events.py
            old = json.loads((mdir / 'map.json').read_text(encoding='utf-8'))
            header['connections'] = old.get('connections')
            preserve_interior_warps(old, groups, warps, report['closed_doors'][src])
            for k in ('object_events', 'bg_events', 'coord_events'):
                header[k] = old.get(k, [])
        if src == 'LavaridgeTown':
            # Append after the public interiors to preserve existing return IDs.
            spring_warp = dict(x=9, y=2, elevation=0, dest_map=mid(src) + '_POKEMON_CENTER_1F', dest_warp_id='3')
            if spring_warp not in warps:
                warps.append(spring_warp)
                report['closed_doors'][src].remove('MAP_LAVARIDGE_TOWN_POKEMON_CENTER_1F')
            spring_index = warps.index(spring_warp)
        write_json(mdir / 'map.json', header)
        if not (mdir / 'scripts.inc').exists():
            (mdir / 'scripts.inc').write_text(f'@ Hoenn batch {a.batch} (scripts/install_hoenn_batch2.py).\n{name}_MapScripts::\n\t.byte 0\n', encoding='utf-8', newline='\n')
        register_map(groups, GROUP, name)
        report['maps'][name] = {'layout': lid, 'secondary': secondary, 'music': music, 'warps': len(warps)}

    # Connections of every installed exterior, both directions from the Emerald headers.
    for src in INSTALLED:
        path = g / 'data/maps' / ('Hoenn_' + src) / 'map.json'
        header = json.loads(path.read_text(encoding='utf-8'))
        # Dive links are installed separately from Emerald's surface headers.
        dives = [c for c in header.get('connections') or [] if c['direction'] == 'dive']
        surface = [{'map': mid(em_ids[c['map']]), 'offset': c['offset'], 'direction': c['direction']}
                   for c in headers[src].get('connections') or [] if c['map'] in em_ids]
        header['connections'] = surface + dives or None
        write_json(path, header)
        if header['connections'] and 'Hoenn_' + src not in groups['connections_include_order']:
            groups['connections_include_order'].append('Hoenn_' + src)

    # Pokemon Center and Mart (FireRed layouts), heal location, Fly.
    heals_path = g / 'src/data/heal_locations.json'
    heals = json.loads(heals_path.read_text(encoding='utf-8'))
    rm_path, flags_path = g / 'src/region_map.c', g / 'include/constants/flags.h'
    rm, flags = rm_path.read_text(encoding='utf-8'), flags_path.read_text(encoding='utf-8')
    for town, (doors, heal, flag_slot) in TOWNS.items():
        ext, ext_id = 'Hoenn_' + town, mid(town)
        door_index = {kind: next(i for i, w in enumerate(kept[town]) if (w['x'], w['y']) == cell) for cell, kind in doors.items()}
        items = []
        if 'Mart' in doors.values():  # Lilycove uses its Department Store instead.
            mart_block = (em / f'data/maps/{town}_Mart/scripts.inc').read_text(encoding='utf-8')
            label = f'{town}_Mart_Pokemart_Expanded:' if f'{town}_Mart_Pokemart_Expanded:' in mart_block else f'{town}_Mart_Pokemart:'
            items = re.findall(r'\.2byte (ITEM_\w+)', mart_block.split(label)[1].split('pokemartlistend')[0])
        heal_id = 'HEAL_LOCATION_' + snake(town)
        section = headers[town]['region_map_section']
        for kind in doors.values():
            name, interior = f'{ext}_{kind}', f'{ext_id}_{snake(kind)}'
            center = kind.startswith('Pokemon')
            layout, cells = ('LAYOUT_POKEMON_CENTER_1F', [(6, 8), (7, 8), (8, 8)]) if center else ('LAYOUT_MART', [(3, 7), (4, 7), (5, 7)])
            npc = ('OBJ_EVENT_GFX_NURSE', 7, 2, f'{name}_EventScript_Nurse') if center else ('OBJ_EVENT_GFX_CLERK', 2, 3, f'{name}_EventScript_Clerk')
            header = {'id': interior, 'name': name, 'layout': layout, 'music': 'MUS_POKE_CENTER', 'region_map_section': section,
                      'requires_flash': False, 'weather': 'WEATHER_NONE', 'map_type': 'MAP_TYPE_INDOOR', 'allow_cycling': False,
                      'allow_escaping': False, 'allow_running': False, 'show_map_name': False, 'floor_number': 0,
                      'battle_scene': 'MAP_BATTLE_SCENE_NORMAL', 'connections': None,
                      'object_events': staff_for_interior(layout, npc),
                      'warp_events': [{'x': x, 'y': y, 'elevation': 3, 'dest_map': ext_id, 'dest_warp_id': str(door_index[kind])} for x, y in cells],
                      'coord_events': [], 'bg_events': []}
            mdir = g / 'data/maps' / name
            mdir.mkdir(parents=True, exist_ok=True)
            spring = center and town == 'LavaridgeTown'
            if spring:
                header['warp_events'].append(dict(x=1, y=1, elevation=0, dest_map=ext_id, dest_warp_id=str(spring_index)))
            write_json(mdir / 'map.json', header)
            if center:
                script = (f'@ Hoenn batch 2: FireRed Pokemon Center layout (scripts/install_hoenn_batch2.py).\n{name}_MapScripts::\n'
                          f'\tmap_script MAP_SCRIPT_ON_TRANSITION, {name}_OnTransition\n\tmap_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume\n\t.byte 0\n\n'
                          f'{name}_OnTransition::\n\tsetrespawn {heal_id}\n\tend\n\n'
                          f'{name}_EventScript_Nurse::\n\tlock\n\tfaceplayer\n\tcall EventScript_PkmnCenterNurse\n\trelease\n\tend\n')
            else:
                rows = ''.join(f'\t.2byte {i}\n' for i in items)
                script = (f'@ Hoenn batch 2: FireRed Mart layout; pokeemerald {town}_Mart list.\n{name}_MapScripts::\n\t.byte 0\n\n'
                          f'{name}_EventScript_Clerk::\n\tgoto_if_questlog EventScript_ReleaseEnd\n\tlock\n\tfaceplayer\n\tmessage Text_MayIHelpYou\n\twaitmessage\n'
                          f'\tpokemart {name}_Items\n\tmsgbox Text_PleaseComeAgain\n\trelease\n\tend\n\n\t.align 2\n{name}_Items::\n{rows}\t.2byte ITEM_NONE\n\trelease\n\tend\n')
            if spring:
                script = script.replace('\tmap_script MAP_SCRIPT_ON_TRANSITION',
                                        f'\tmap_script MAP_SCRIPT_ON_LOAD, {name}_OnLoad\n\tmap_script MAP_SCRIPT_ON_TRANSITION')
                script += f'\n{name}_OnLoad::\n\tsetmetatile 1, 1, 0x2DE, FALSE\n\tend\n'
            (mdir / 'scripts.inc').write_text(script, encoding='utf-8', newline='\n')
            register_map(groups, GROUP, name)
            report['maps'][name] = {'layout': layout, **({'heal_location': heal_id} if center else {'items': items})}
        if heal_id not in {h['id'] for h in heals['heal_locations']}:
            heals['heal_locations'].append({'id': heal_id, 'map': ext_id, 'x': heal[0], 'y': heal[1],
                                            'respawn_map': f'{ext_id}_POKEMON_CENTER_1F', 'respawn_npc': 1})
        flag = 'FLAG_WORLD_MAP_' + snake(town)
        if f'#define {flag} ' not in flags:
            last = max(re.findall(r'#define FLAG_WORLD_MAP_\w+ +FLAG_0x8C\w\n', flags), key=flags.index)
            flags = flags.replace(last, last + f'#define {flag:<58} {flag_slot}\n', 1)
        row = f'    [{section}]'
        if row not in rm:
            anchor = '    [MAPSEC_PETALBURG_CITY]  = {MAP(MAP_HOENN_PETALBURG_CITY),  HEAL_LOCATION_PETALBURG_CITY},\n'
            assert rm.count(anchor) == 1
            rm = rm.replace(anchor, anchor + f'{row + " " * max(1, 25 - len(row))}= {{MAP({ext_id}), {heal_id}}},\n')
        case = f'    case {section}:\n'
        if case not in rm:
            anchor = '    case MAPSEC_PETALBURG_CITY:\n        return FlagGet(FLAG_WORLD_MAP_PETALBURG_CITY) ? MAPSECTYPE_VISITED : MAPSECTYPE_NOT_VISITED;\n'
            assert rm.count(anchor) == 1
            rm = rm.replace(anchor, anchor + case + f'        return FlagGet({flag}) ? MAPSECTYPE_VISITED : MAPSECTYPE_NOT_VISITED;\n')
    write_json(heals_path, heals)
    rm_path.write_text(rm, encoding='utf-8', newline='\n')
    flags_path.write_text(flags, encoding='utf-8', newline='\n')

    # Pokemon Center / Mart doors on each town's General + secondary pair (FireRed matches the exact pair).
    doors_h = g / 'src/data/hoenn_pilot_doors.h'
    dt = g / 'src/data/door_tilesets.h'
    for town in TOWNS:
        secondary = EXTERIORS[town][1]
        table = 'sHoennPilotDoors_' + secondary.removeprefix('gTileset_HoennPilot')
        t = doors_h.read_text(encoding='utf-8')
        if f'{table}[]' not in t:
            t += (f'static const struct DoorGraphics {table}[] = {{\n'
                  + ''.join(f'    {{0x{m:03X}, {snd}, DOOR_SIZE_1x2, sHoennDoorTiles_{sym}, sHoennDoorPalettes_{sym}}},\n' for m, sym, snd in DOORS)
                  + '    {}\n};\n')
            doors_h.write_text(t, encoding='utf-8', newline='\n')
        t = dt.read_text(encoding='utf-8')
        if f' {table}}}' not in t:
            t = t.replace('#include "hoenn_pilot_doors.h"\n', f'extern const struct Tileset {secondary};\n#include "hoenn_pilot_doors.h"\n')
            t = t.replace('    {NULL, NULL, NULL}', f'    {{&gTileset_HoennPilotGeneral, &{secondary}, {table}}},\n    {{NULL, NULL, NULL}}')
            dt.write_text(t, encoding='utf-8', newline='\n')

    secs_path = g / 'src/data/region_map/region_map_sections.json'
    secs = json.loads(secs_path.read_text(encoding='utf-8'))
    for e in secs['map_sections']:
        if e['id'] in SECTION_NAMES:
            e['hoenn_name'] = SECTION_NAMES[e['id']]
    write_json(secs_path, secs)
    (g / 'data/layouts/layouts.json').write_text(json.dumps(layouts, indent=2) + '\n', encoding='utf-8', newline='\n')
    write_json(g / 'data/maps/map_groups.json', groups)
    es = g / 'data/event_scripts.s'
    t = es.read_text(encoding='utf-8')
    for name in (m for key in group_family(groups, GROUP) for m in groups[key]):
        line = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in t:
            last = max((l for l in t.splitlines(True) if l.startswith('\t.include "data/maps/Hoenn_')), key=t.index)
            t = t.replace(last, last + line, 1)
    es.write_text(t, encoding='utf-8', newline='\n')
    write_json(a.report, report)
    print(json.dumps({k: len(v) for k, v in report.items()}))


if __name__ == '__main__':
    main()
