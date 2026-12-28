"""Append HNS Routes 28, 47, 48 and their entrances to an existing Johto pilot."""
import argparse
import json
if __package__:
    from .region_groups import register_map
else:
    from region_groups import register_map
from pathlib import Path
import shutil
import struct

from install_johto_pilot import TILESETS, RULES, behavior_names, convert_attributes


ROUTES = ('Route28', 'Route47', 'Route48', 'ReceptionGate', 'CliffEdgeGate', 'CliffEdgeCave')
ANCHORS = ('Route26North', 'CianwoodCity')
RECEPTION = ('JohtoPilotReception', 'secondary/pokemon_center_white',
             'secondary/johto_pilot_reception', 'NULL')
SETS = {**TILESETS, 'gTileset_PokemonCenter_White': RECEPTION}


def write(path, text):
    path.write_text(text, encoding='utf8', newline='\n')


def save(path, data):
    write(path, json.dumps(data, indent=2) + '\n')


def append(path, symbol, code):
    text = path.read_text(encoding='utf8')
    if symbol not in text:
        write(path, text.rstrip() + '\n\n' + code + '\n')


def reception_tiles(hns, game, spec=RECEPTION):
    name, src, dst, _ = spec
    source, target = hns / 'data/tilesets' / src, game / 'data/tilesets' / dst
    (target / 'palettes').mkdir(parents=True, exist_ok=True)
    palettes = [f'palettes/{i:02}.pal' for i in range(13)]
    for filename in ['tiles.png', 'metatiles.bin', *palettes]:
        shutil.copyfile(source / filename, target / filename)
    folder = game / 'src/data/tilesets'
    base = 'data/tilesets/' + dst
    append(folder / 'graphics.h', 'gTilesetTiles_' + name,
           f'const u32 gTilesetTiles_{name}[] = INCBIN_U32("{base}/tiles.4bpp.lz");\n'
           f'const u16 gTilesetPalettes_{name}[][16] = {{\n'
           + ''.join(f'    INCBIN_U16("{base}/{p[:-4]}.gbapal"),\n' for p in palettes) + '};')
    append(folder / 'metatiles.h', 'gMetatiles_' + name,
           f'const u16 gMetatiles_{name}[] = INCBIN_U16("{base}/metatiles.bin");\n'
           f'const u32 gMetatileAttributes_{name}[] = INCBIN_U32("{base}/metatile_attributes.bin");')
    append(folder / 'headers.h', 'gTileset_' + name, f'''const struct Tileset gTileset_{name} =
{{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_{name},
    .palettes = gTilesetPalettes_{name},
    .metatiles = gMetatiles_{name},
    .metatileAttributes = gMetatileAttributes_{name},
    .callback = NULL,
}};''')


def extend_attributes(hns, game, layouts, sets=SETS, rules=RULES):
    names = behavior_names(hns / 'include/constants/metatile_behaviors.h')
    used = {}
    for layout in layouts.values():
        if (layout['width'] + 15) * (layout['height'] + 14) > 0x2800:
            raise ValueError('Virtual map too large: ' + layout['name'])
        for field in ('border_filepath', 'blockdata_filepath'):
            for block, in struct.iter_unpack('<H', (hns / layout[field]).read_bytes()):
                tile = block & 1023
                symbol = layout['primary_tileset' if tile < 640 else 'secondary_tileset']
                used.setdefault(symbol, set()).add(tile if tile < 640 else tile - 640)
    for symbol, ids in used.items():
        name, src, dst, _ = sets[symbol]
        raw = (hns / 'data/tilesets' / src / 'metatile_attributes.bin').read_bytes()
        path = game / 'data/tilesets' / dst / 'metatile_attributes.bin'
        attrs = bytearray(path.read_bytes()) if path.exists() else bytearray(len(raw) * 2)
        for i in ids:
            value = struct.unpack_from('<H', raw, 2 * i)[0]
            behavior = value & 255
            converted = convert_attributes(struct.pack('<H', value), {behavior: rules[names[behavior]][0]})
            old = attrs[i * 4:i * 4 + 4]
            if any(old) and old != converted:
                raise ValueError(f'Conflicting metatile {name} {i}')
            attrs[i * 4:i * 4 + 4] = converted
        if not path.exists() or path.read_bytes() != attrs:
            path.write_bytes(attrs)


def bind_doors(game):
    # The two Reception entrances use the existing 0x15B sliding door.
    path = game / 'src/data/door_tilesets.h'
    text = path.read_text(encoding='utf8')
    if 'gTileset_JohtoPilotViridianCity' not in text:
        text = text.replace('extern const struct Tileset gTileset_JohtoPilotNorthEast;',
                            'extern const struct Tileset gTileset_JohtoPilotViridianCity;\n'
                            'extern const struct Tileset gTileset_JohtoPilotNorthEast;')
    for primary in ('General', 'NorthEast'):
        line = ('    {&gTileset_JohtoPilot' + primary
                + ', &gTileset_JohtoPilotViridianCity, sJohtoPilotDoors_Goldenrod},\n')
        if line not in text:
            text = text.replace('    {NULL, NULL, NULL}', line + '    {NULL, NULL, NULL}')
    write(path, text)


def install(hns, game):
    reception_tiles(hns, game)
    bind_doors(game)
    install_maps(hns, game, ROUTES, ANCHORS, SETS, 'gMapGroup_Johto')


def install_maps(hns, game, routes, anchors, sets, group, section=None, rules=RULES):
    source = {n: json.loads((hns / 'data/maps' / n / 'map.json').read_text(encoding='utf8')) for n in routes + anchors}
    layouts = {l['id']: l for l in json.loads((hns / 'data/layouts/layouts.json').read_text(encoding='utf8'))['layouts'] if 'id' in l}
    incoming = {n: layouts[source[n]['layout']] for n in routes}
    groups_path = game / 'data/maps/map_groups.json'
    layouts_path = game / 'data/layouts/layouts.json'
    scripts_path = game / 'data/event_scripts.s'
    groups, installed = json.loads(groups_path.read_text(encoding='utf8')), json.loads(layouts_path.read_text(encoding='utf8'))
    scripts = scripts_path.read_text(encoding='utf8')
    paths = {n: game / f'data/maps/Johto_{n}/map.json' for n in source}
    maps = {n: json.loads(p.read_text(encoding='utf8')) for n, p in paths.items() if p.is_file()}
    ids = {m['id']: n for n, m in source.items()}
    extend_attributes(hns, game, incoming, sets, rules)
    for n in routes:
        name, layout = 'Johto_' + n, incoming[n]
        layout_id = layout['id'].replace('LAYOUT_', 'LAYOUT_JOHTO_', 1)
        dest = game / 'data/layouts' / name
        dest.mkdir(parents=True, exist_ok=True)
        row = dict(id=layout_id, name=name + '_Layout', width=layout['width'], height=layout['height'],
                   border_width=2, border_height=2)
        for key in ('primary_tileset', 'secondary_tileset'):
            row[key] = 'gTileset_' + sets[layout[key]][0]
        for key, file in [('border_filepath', 'border.bin'), ('blockdata_filepath', 'map.bin')]:
            row[key] = f'data/layouts/{name}/{file}'
            shutil.copyfile(hns / layout[key], dest / file)
        if not any(l.get('id') == layout_id for l in installed['layouts']):
            installed['layouts'].append(row)
        register_map(groups, group, name)
        if n not in maps:
            m = dict(source[n], id=source[n]['id'].replace('MAP_', 'MAP_JOHTO_', 1),
                     name=name, layout=layout_id, music='MUS_ROUTE24' if n in ('Route28', 'ReceptionGate') else 'MUS_ROUTE11',
                     connections=None, object_events=[], warp_events=[], coord_events=[], bg_events=[], floor_number=0)
            if section:
                m.update(region_map_section=section, show_map_name=False)
            elif n not in ('Route28', 'Route47', 'Route48'):
                m['region_map_section'] = 'MAPSEC_ROUTE_28' if n == 'ReceptionGate' else 'MAPSEC_ROUTE_47'
            maps[n] = m
        paths[n].parent.mkdir(parents=True, exist_ok=True)
        inc = paths[n].with_name('scripts.inc')
        if not inc.exists():
            write(inc, f'{name}_MapScripts::\n\t.byte 0\n')
        line = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in scripts:
            last = max(i for i, text in enumerate(scripts.splitlines()) if 'data/maps/Johto_' in text)
            lines = scripts.splitlines(True)
            lines.insert(last + 1, line)
            scripts = ''.join(lines)

    # Preserve every existing index in Cianwood and Route 26 North.
    indices = {}
    for n, header in source.items():
        m = maps[n]
        for edge in header['connections'] or []:
            target = ids.get(edge['map'])
            if target:
                connection = dict(edge, map=maps[target]['id'])
                if connection not in (m['connections'] or []):
                    m['connections'] = (m['connections'] or []) + [connection]
        if m['connections'] and m['name'] not in groups['connections_include_order']:
            groups['connections_include_order'].append(m['name'])
        for i, warp in enumerate(header['warp_events']):
            if warp['dest_map'] not in ids:
                continue
            existing = m['warp_events']
            matches = [j for j, w in enumerate(existing) if (w['x'], w['y']) == (warp['x'], warp['y'])]
            if not matches:
                matches.append(len(existing))
                existing.append(dict(warp))
            indices[n, i] = matches[0]
    for (n, i), j in indices.items():
        warp = source[n]['warp_events'][i]
        target = ids[warp['dest_map']]
        maps[n]['warp_events'][j].update(dest_map=maps[target]['id'],
                                         dest_warp_id=str(indices[target, int(warp['dest_warp_id'])]))
    for n, m in maps.items():
        save(paths[n], m)
    save(layouts_path, installed)
    save(groups_path, groups)
    write(scripts_path, scripts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hns', type=Path, required=True)
    parser.add_argument('--game', type=Path, required=True)
    args = parser.parse_args()
    install(args.hns, args.game)
