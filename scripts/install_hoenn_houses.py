"""Append single-floor Hoenn buildings without renumbering maps or exterior exits."""
import argparse
import json
import struct
from pathlib import Path

from PIL import Image
from hoenn_residents import install_resident
from convert_hoenn_interiors import packed_sheet, palettes, write_palettes, rendered_entry
from region_tilesets import behavior_names, convert_attributes, convert_entries, words

TOWNS = ('PacifidlogTown', 'MossdeepCity', 'SootopolisCity', 'DewfordTown',
         'FallarborTown', 'FortreeCity', 'LavaridgeTown', 'LilycoveCity',
         'MauvilleCity', 'OldaleTown', 'PetalburgCity', 'RustboroCity',
         'SlateportCity', 'VerdanturfTown')
GROUP = 'gMapGroup_HoennInteriors'
BEHAVIORS = {'MB_NORMAL': 0, 'MB_COUNTER': 0x80, 'MB_IMPASSABLE_SOUTH_AND_NORTH': 0xD2,
             'MB_BOOKSHELF': 0x81, 'MB_PICTURE_BOOK_SHELF': 0x81,
             'MB_TELEVISION': 0x86, 'MB_SOUTH_ARROW_WARP': 0x65, 'MB_VASE': 0}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode())


def install_tiles(game, source, used, *, secondary='generic_building', target_name='house', behaviors=BEHAVIORS,
                  general=False):
    root = source / 'data/tilesets'
    folder = root / 'secondary' / secondary
    target = game / 'data/tilesets/secondary' / ('hoenn_pilot_' + target_name)
    old = (folder / 'metatiles.bin').read_bytes()
    attrs = words((folder / 'metatile_attributes.bin').read_bytes())
    names = behavior_names(source / 'include/constants/metatile_behaviors.h')
    src = Image.open(folder / 'tiles.png')
    src_base = root / ('primary/general' if general else 'primary/building')
    dst_base = game / 'data/tilesets/primary' / ('hoenn_pilot' if general else 'hoenn_pilot_building')
    primary = Image.open(src_base / 'tiles.png')
    dst_primary = Image.open(dst_base / 'tiles.png')
    dst_meta = (dst_base / 'metatiles.bin').read_bytes()
    src_meta = (src_base / 'metatiles.bin').read_bytes()
    pal = palettes(folder)
    old_pal = {**palettes(src_base), **{i: pal[i] for i in range(6, 12)}}
    new_pal = {**palettes(dst_base),
               **{i+1: pal[i] for i in range(6, 12)}}
    ids = sorted(i-512 for i in used if i >= 512)
    parts = [old[i*16:i*16+16] for i in ids]
    tiles = sorted({v & 1023 for part in parts for v in words(part) if v & 1023 >= 512})
    if max(len(ids), len(tiles)) > 384:
        raise ValueError('Secondary tileset too large')
    sheet = packed_sheet(src, [t-512 for t in tiles])
    tile_map = {**{i:i for i in range(512)}, **{t:640+j for j,t in enumerate(tiles)}}
    palette_map = {i:i+int(i>=6) for i in range(12)}
    meta, attributes = bytearray(), bytearray()
    pairs = [(src_meta[i*16:i*16+16], dst_meta[i*16:i*16+16]) for i in used if i<512]
    for i, part in zip(ids, parts):
        packed = convert_entries(part, tile_map, palette_map)
        pairs.append((part, packed))
        meta.extend(packed)
        kind = attrs[i] & 255
        attributes.extend(convert_attributes(struct.pack('<H', attrs[i]), {kind: behaviors[names[kind]]}))
    for before, after in pairs:
        for a,b in zip(words(before), words(after), strict=True):
            if rendered_entry(a, primary, src, 512, old_pal) != rendered_entry(b, dst_primary, sheet, 640, new_pal):
                raise ValueError(f'Pixel mismatch on tile {a}')
    if not target.exists():
        write_palettes(target, {i+1: pal[i] for i in range(6,12)})
    sheet.save(target / 'tiles.png')
    (target / 'metatiles.bin').write_bytes(meta)
    (target / 'metatile_attributes.bin').write_bytes(attributes)
    print(len(pairs), 'metatiles checked,', len(tiles), 'secondary tiles')
    return {v+512:640+i for i,v in enumerate(ids)}


# Reuse the Kanto services and the friendship check from Devon (no Daisy dialogue).
SERVICES = {
    'FallarborTown_MoveRelearnersHouse': (4, 4, 'BLACK_BELT', 'TwoIsland_House_EventScript_MoveManiac'),
    'LilycoveCity_MoveDeletersHouse': (4, 4, 'OLD_MAN_1', 'FuchsiaCity_House3_EventScript_MoveDeleter'),
    'SlateportCity_NameRatersHouse': (7, 5, 'OLD_MAN_2', 'LavenderTown_House2_EventScript_NameRater'),
    'VerdanturfTown_FriendshipRatersHouse': (3, 4, 'WOMAN_2', 'Hoenn_RustboroCity_DevonCorp_2F_Friendship'),
}


def install_service(header):
    service = SERVICES.get(header['name'].removeprefix('Hoenn_'))
    if service is None:
        return
    x, y, sprite, label = service
    staff = header['object_events']
    if not any(o['script'] == label for o in staff):
        if any((o['x'], o['y']) == (x, y) for o in staff):
            raise ValueError(f"{header['name']}: service position occupied")
        staff.append(dict(type='object', graphics_id='OBJ_EVENT_GFX_'+sprite,
                          x=x, y=y, elevation=3, movement_type='MOVEMENT_TYPE_FACE_DOWN',
                          movement_range_x=0, movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
                          trainer_sight_or_berry_tree_id='0', script=label, flag='0'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Local Emerald reference')
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    args = parser.parse_args()
    source, game = args.source, args.game
    data = game / 'data'
    groups = read(data / 'maps/map_groups.json')
    layouts = read(data / 'layouts/layouts.json')
    originals = {l['id']:l for l in read(source/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    homes, used = [], set()
    for town in TOWNS:
        outside = read(source/f'data/maps/{town}/map.json')
        for path in sorted((source/'data/maps').glob(town+'_*/map.json')):
            entry = read(path)
            layout = originals[entry['layout']]
            if layout['secondary_tileset'] != 'gTileset_GenericBuilding':
                continue
            doors = [w for w in outside['warp_events'] if w['dest_map']==entry['id']]
            if not doors or len(entry['warp_events']) != 2:
                continue
            if len(doors) != 1 or any(w['dest_map'] != outside['id'] for w in entry['warp_events']):
                raise ValueError(f"Check exits for {entry['name']}")
            homes.append((town, entry, layout, doors[0]))
            for field in ('border_filepath','blockdata_filepath'):
                used.update(v & 1023 for v in words((source/layout[field]).read_bytes()))
    if len(homes) != 52:
        raise ValueError('Unexpected number of houses')
    remap = install_tiles(game, source, used)
    if GROUP not in groups['group_order']:
        groups['group_order'].append(GROUP)
        groups[GROUP] = []
    scripts = (data/'event_scripts.s').read_text(encoding='utf8')
    for town, h, l, door in homes:
        name = 'Hoenn_'+h['name']
        mid = h['id'].replace('MAP_', 'MAP_HOENN_', 1)
        lid = l['id'].replace('LAYOUT_', 'LAYOUT_HOENN_', 1)
        directory = 'data/layouts/Hoenn_'+Path(l['blockdata_filepath']).parent.name
        layout = dict(id=lid, name=Path(directory).name+'_Layout', width=l['width'], height=l['height'],
                      border_width=l.get('border_width', 2), border_height=l.get('border_height', 2),
                      primary_tileset='gTileset_HoennPilotBuilding', secondary_tileset='gTileset_HoennPilotHouse')
        for field in ('border_filepath','blockdata_filepath'):
            layout[field] = directory+'/'+Path(l[field]).name
            dest = game/layout[field]
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(b''.join(struct.pack('<H', (v & 0xFC00) | remap.get(v & 1023, v & 1023))
                                      for v in words((source/l[field]).read_bytes())))
        if not any(e.get('id') == lid for e in layouts['layouts']):
            layouts['layouts'].append(layout)
        path = data/f'maps/Hoenn_{town}/map.json'
        city = read(path)
        warps = city['warp_events']
        if not any(w['dest_map']==mid for w in warps):
            warps.append(dict(door, dest_map=mid, dest_warp_id='0'))
        index = next(i for i,w in enumerate(warps) if w['dest_map']==mid)
        write(path, city)
        header = dict(h, id=mid, name=name, layout=lid, music='MUS_PALLET', weather='WEATHER_NONE',
                      battle_scene='MAP_BATTLE_SCENE_NORMAL', floor_number=0, object_events=[], coord_events=[], bg_events=[])
        header['warp_events'] = [dict(w,dest_map=city['id'],dest_warp_id=str(index)) for w in h['warp_events']]
        dest = data/f'maps/{name}/map.json'
        if dest.exists():
            header = read(dest)
            for w in header['warp_events']:
                if w['dest_map']==city['id']:
                    w['dest_warp_id']=str(index)
        dest.parent.mkdir(parents=True, exist_ok=True)
        script = dest.with_name('scripts.inc')
        if not script.exists():
            script.write_bytes(f'{name}_MapScripts::\n\t.byte 0\n'.encode())
        install_service(header)
        install_resident(header, script)
        write(dest, header)
        if name not in groups[GROUP]:
            groups[GROUP].append(name)
        include = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if include not in scripts:
            anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
            scripts = scripts.replace(anchor, anchor+include, 1)
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json', layouts)
    (data/'event_scripts.s').write_bytes(scripts.encode())


if __name__ == '__main__':
    main()
