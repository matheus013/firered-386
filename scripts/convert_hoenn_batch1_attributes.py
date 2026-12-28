"""Fill in the Hoenn pilot metatile attributes used by batch 1 (Oldale, Routes 102/103, Petalburg).

convert_hoenn_attributes.py only converted the metatiles Littleroot and Route 101 use; the rest of
the tables stayed zero, so batch 1's doors, water and east ledges had no behavior. This patches
only entries that are still zero and used by a batch-1 layout, from the Emerald source, with the
same FireRed values the stock tilesets use for each behavior. Layer bits come from the source.

Run from the repository root:
  python scripts/convert_hoenn_batch1_attributes.py --source ../map-references/pokeemerald
"""
import argparse
import json
from pathlib import Path
import struct

from region_tilesets import behavior_names

GAME = Path('games/super-fire-red')
LAYOUTS = ['LAYOUT_HOENN_OLDALE_TOWN', 'LAYOUT_HOENN_ROUTE102', 'LAYOUT_HOENN_ROUTE103',
           'LAYOUT_HOENN_PETALBURG_CITY']
# Emerald behavior -> FireRed attribute (without layer bits). Values are the ones FireRed's own
# tilesets use most for that behavior (water: surf terrain bit 10 and water encounters bit 25).
RULES = {
    'MB_DEEP_WATER': (0x02000412, 'surfable deep water, no Dive transition'),
    'MB_SOOTOPOLIS_DEEP_WATER': (0x02000412, 'surfable deep water in the caldera'),
    'MB_INTERIOR_DEEP_WATER': (0x02000412, 'surfable deep water, no Dive transition'),
    'MB_EASTWARD_CURRENT': (0x02000450, 'FireRed eastward current'),
    'MB_WESTWARD_CURRENT': (0x02000451, 'FireRed westward current'),
    'MB_NORTHWARD_CURRENT': (0x02000452, 'FireRed northward current'),
    'MB_SOUTHWARD_CURRENT': (0x02000453, 'FireRed southward current'),
    **{f'MB_PACIFIDLOG_{part}': (0, 'walkable fixed plank without wobble animation')
       for part in ('VERTICAL_LOG_TOP', 'VERTICAL_LOG_BOTTOM', 'HORIZONTAL_LOG_LEFT', 'HORIZONTAL_LOG_RIGHT')},
    'MB_CAVE': (0x01000008, 'cave floor with land encounters, as in FireRed caves'),
    'MB_SHORT_GRASS': (0x00000000, 'FireRed has no short grass (Emerald only draws a step effect)'),
    'MB_IMPASSABLE_NORTH': (0x00000032, 'same name'),
    'MB_SECRET_BASE_SPOT_BLUE_CAVE': (0, 'FireRed has no secret bases'), 'MB_SECRET_BASE_SPOT_RED_CAVE': (0, 'FireRed has no secret bases'),
    'MB_SECRET_BASE_SPOT_BROWN_CAVE': (0, 'FireRed has no secret bases'), 'MB_SECRET_BASE_SPOT_YELLOW_CAVE': (0, 'FireRed has no secret bases'),
    'MB_SECRET_BASE_SPOT_TREE_LEFT': (0, 'FireRed has no secret bases'), 'MB_SECRET_BASE_SPOT_TREE_RIGHT': (0, 'FireRed has no secret bases'),
    'MB_SECRET_BASE_SPOT_SHRUB': (0, 'FireRed has no secret bases'),
    # batch 2 (Route 104, Petalburg Woods, Rustboro)
    'MB_TALL_GRASS': (0x01000202, 'tall grass, land encounters'),
    'MB_JUMP_SOUTH': (0x0000003B, 'south ledge'), 'MB_JUMP_WEST': (0x00000039, 'west ledge'),
    'MB_SAND': (0x00000021, 'same name'), 'MB_PUDDLE': (0x00000016, 'same name'),
    'MB_NON_ANIMATED_DOOR': (0x00000060, 'FR MB_CAVE_DOOR (Petalburg Woods entrances)'),
    'MB_NORTH_ARROW_WARP': (0x00000064, 'same name'), 'MB_SOUTH_ARROW_WARP': (0x00000065, 'same name'),
    'MB_DEEP_SOUTH_WARP': (0x00000065, 'FireRed has no deep south warp; south arrow warp'),
    'MB_REFLECTION_UNDER_BRIDGE': (0x02000410, 'water under the Route 104 bridge: surfable pond water'),
    'MB_ANIMATED_DOOR': (0x00000069, 'FR MB_WARP_DOOR'),
    'MB_JUMP_EAST': (0x00000038, 'east ledge'),
    'MB_MOUNTAIN_TOP': (0x0000000C, 'FR MB_MOUNTAIN_TOP'),
    'MB_OCEAN_WATER': (0x02000415, 'FR ocean water: surfable, water encounters'),
    'MB_POND_WATER': (0x02000410, 'FR pond water: surfable, water encounters'),
    'MB_DEEP_SAND': (0x00000021, 'batch 6: Route 111 desert; FireRed has no deep sand, MB_SAND leaves the same prints'),
    'MB_HOT_SPRINGS': (0x00000028, 'batch 8: Lavaridge hot springs; same name in FireRed'),
    'MB_ASHGRASS': (0x01000202, 'batch 9: Route 113 ash grass; FireRed has no ash (no soot): tall grass with land encounters'),
    'MB_WATERFALL': (0x02000413, 'batch 10: Route 114 waterfall; same name in FireRed (Waterfall), water terrain and encounters'),
    'MB_LONG_GRASS': (0x01000202, 'batch 11: Route 119; FireRed has no long grass: tall grass with land encounters'),
    'MB_LONG_GRASS_SOUTH_EDGE': (0x01000202, 'batch 11: Route 119; FireRed has no long grass: tall grass with land encounters'),
    'MB_SHALLOW_WATER': (0x00000017, 'batch 12: Lilycove shore; same name in FireRed (walkable, splash)'),
    'MB_STAIRS_OUTSIDE_ABANDONED_SHIP': (0, 'batch 15: ship entrance closed; keep source elevation/collision, no Emerald bridge behavior'),
    'MB_WATER_DOOR': (0x02000415, 'batch 12: water entrance (Aqua Hideout, Ancient Tomb area); closed here, ocean water'),
    # No FireRed counterpart: left as normal terrain (their cells keep the map's collision).
    'MB_BRIDGE_OVER_POND_HIGH': (0, 'batch 12: Route 120 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_BRIDGE_OVER_POND_MED': (0, 'batch 12: Route 120 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_BRIDGE_OVER_POND_HIGH_EDGE_1': (0, 'batch 12: Route 120 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_BRIDGE_OVER_POND_HIGH_EDGE_2': (0, 'batch 12: Route 120 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_BRIDGE_OVER_POND_MED_EDGE_1': (0, 'batch 12: Route 120 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_BRIDGE_OVER_POND_MED_EDGE_2': (0, 'batch 12: Route 120 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_FORTREE_BRIDGE': (0, 'batch 11: Fortree plank bridges; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_HORIZONTAL_RAIL': (0, 'batch 11: Route 119 Acro Bike rail; FireRed has no Acro Bike, so it is walkable'),
    'MB_VERTICAL_RAIL': (0, 'batch 11: Route 119 Acro Bike rail; FireRed has no Acro Bike, so it is walkable'),
    'MB_ISOLATED_HORIZONTAL_RAIL': (0, 'batch 11: Route 119 Acro Bike rail; FireRed has no Acro Bike, so it is walkable'),
    'MB_ISOLATED_VERTICAL_RAIL': (0, 'batch 11: Route 119 Acro Bike rail; FireRed has no Acro Bike, so it is walkable'),
    'MB_NO_RUNNING': (0, 'batch 8: two Lavaridge tiles; FireRed has no no-running behavior'),
    'MB_MUDDY_SLOPE': (0, 'batch 6: four Route 111 tiles; FireRed has no Mach Bike slope'),
    'MB_BRIDGE_OVER_OCEAN': (0, 'batch 5: Route 110 Cycling Road deck; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_BIKE_BRIDGE_OVER_BARRIER': (0, 'batch 5: Cycling Road deck; FireRed has no bridge behavior'),
    'MB_VASE': (0, 'batch 5: Slateport decoration; no FireRed behavior'),
    'MB_BERRY_TREE_SOIL': (0, 'berry trees are left out of batch 1'),
    'MB_SECRET_BASE_WALL': (0, 'FireRed has no secret bases'),
    'MB_JUMP_SOUTHEAST': (0, 'source has no movement for diagonal jumps'),
    'MB_JUMP_SOUTHWEST': (0, 'source has no movement for diagonal jumps'),
}
LAYOUTS_2 = ['LAYOUT_HOENN_ROUTE104', 'LAYOUT_HOENN_PETALBURG_WOODS', 'LAYOUT_HOENN_RUSTBORO_CITY']
# Batch 3: Route 116 (General + Rustboro), Rusturf Tunnel and Verdanturf (Mauville, compacted metatiles: the
# fourth field names the convert_hoenn_tilesets.py report whose metatile_order maps FireRed ids back to Emerald).
LAYOUTS_3 = ['LAYOUT_HOENN_ROUTE116', 'LAYOUT_HOENN_RUSTURF_TUNNEL', 'LAYOUT_HOENN_VERDANTURF_TOWN']
LAYOUTS_4 = ['LAYOUT_HOENN_ROUTE117', 'LAYOUT_HOENN_MAUVILLE_CITY']
TABLES_4 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/mauville/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_mauville/metatile_attributes.bin', 'gTileset_HoennPilotMauville', 'mauville'),
]
LAYOUTS_5 = ['LAYOUT_HOENN_ROUTE110', 'LAYOUT_HOENN_SLATEPORT_CITY']
TABLES_5 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/mauville/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_mauville/metatile_attributes.bin', 'gTileset_HoennPilotMauville', 'mauville'),
    (640, 'data/tilesets/secondary/slateport/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_slateport/metatile_attributes.bin', 'gTileset_HoennPilotSlateport', 'slateport'),
]
LAYOUTS_6 = ['LAYOUT_HOENN_ROUTE118', 'LAYOUT_HOENN_ROUTE111']
TABLES_6 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/mauville/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_mauville_east/metatile_attributes.bin', 'gTileset_HoennPilotMauvilleEast', 'mauville_east'),
]
LAYOUTS_7 = ['LAYOUT_HOENN_SLATEPORT_CITY', 'LAYOUT_HOENN_ROUTE109']
TABLES_7 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/slateport/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_slateport/metatile_attributes.bin', 'gTileset_HoennPilotSlateport', 'slateport'),
]
LAYOUTS_8 = ['LAYOUT_HOENN_ROUTE112', 'LAYOUT_HOENN_LAVARIDGE_TOWN']
TABLES_8 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/lavaridge/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_lavaridge/metatile_attributes.bin', 'gTileset_HoennPilotLavaridge', 'lavaridge'),
]
LAYOUTS_9 = ['LAYOUT_HOENN_ROUTE113', 'LAYOUT_HOENN_FALLARBOR_TOWN']
TABLES_9 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/fallarbor/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_fallarbor/metatile_attributes.bin', 'gTileset_HoennPilotFallarbor'),
]
LAYOUTS_10 = ['LAYOUT_HOENN_ROUTE114', 'LAYOUT_HOENN_ROUTE115']
TABLES_10 = TABLES_9
LAYOUTS_11 = ['LAYOUT_HOENN_ROUTE119', 'LAYOUT_HOENN_FORTREE_CITY']
TABLES_11 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/fortree/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_fortree/metatile_attributes.bin', 'gTileset_HoennPilotFortree'),
]
LAYOUTS_12 = ['LAYOUT_HOENN_ROUTE120', 'LAYOUT_HOENN_ROUTE121', 'LAYOUT_HOENN_LILYCOVE_CITY']
TABLES_12 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/fortree/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_fortree/metatile_attributes.bin', 'gTileset_HoennPilotFortree'),
    (640, 'data/tilesets/secondary/lilycove/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_lilycove/metatile_attributes.bin', 'gTileset_HoennPilotLilycove'),
]
LAYOUTS_13 = ['LAYOUT_HOENN_ROUTE122', 'LAYOUT_HOENN_ROUTE123']
TABLES_13 = TABLES_12
LAYOUTS_14 = ['LAYOUT_HOENN_ROUTE105', 'LAYOUT_HOENN_ROUTE106', 'LAYOUT_HOENN_DEWFORD_TOWN', 'LAYOUT_HOENN_ROUTE107']
TABLES_14 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/dewford/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_dewford/metatile_attributes.bin', 'gTileset_HoennPilotDewford'),
]
LAYOUTS_15 = ['LAYOUT_HOENN_ROUTE108']
TABLES_15 = [TABLES_14[0],
    (640, 'data/tilesets/secondary/slateport/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_route108/metatile_attributes.bin', 'gTileset_HoennPilotRoute108', 'route108'),
]
LAYOUTS_16 = [f'LAYOUT_HOENN_ROUTE{i}' for i in range(124, 135)] + ['LAYOUT_HOENN_PACIFIDLOG_TOWN']
TABLES_16 = [TABLES_14[0]] + [
    (640, f'data/tilesets/secondary/{name}/metatile_attributes.bin',
     f'data/tilesets/secondary/hoenn_pilot_{name}/metatile_attributes.bin',
     'gTileset_HoennPilot' + name.title(), name)
    for name in ('mossdeep', 'pacifidlog')
]
LAYOUTS_17 = ['LAYOUT_HOENN_MOSSDEEP_CITY']
TABLES_17 = [TABLES_14[0],
    (640, 'data/tilesets/secondary/mossdeep/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_mossdeep_city/metatile_attributes.bin', 'gTileset_HoennPilotMossdeepCity', 'mossdeep_city'),
]
LAYOUTS_18 = ['LAYOUT_HOENN_SOOTOPOLIS_CITY', 'LAYOUT_HOENN_EVER_GRANDE_CITY']
TABLES_18 = [TABLES_14[0],
    (640, 'data/tilesets/secondary/sootopolis/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_sootopolis/metatile_attributes.bin', 'gTileset_HoennPilotSootopolis', 'sootopolis'),
    (640, 'data/tilesets/secondary/ever_grande/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_ever_grande/metatile_attributes.bin', 'gTileset_HoennPilotEverGrande', 'ever_grande'),
]
TABLES_3 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/rustboro/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_rustboro/metatile_attributes.bin', 'gTileset_HoennPilotRustboro'),
    (640, 'data/tilesets/secondary/rusturf_tunnel/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_rusturf_tunnel/metatile_attributes.bin', 'gTileset_HoennPilotRusturfTunnel'),
    (640, 'data/tilesets/secondary/mauville/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_mauville/metatile_attributes.bin', 'gTileset_HoennPilotMauville', 'mauville'),
]
TABLES_2 = [
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/rustboro/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot_rustboro/metatile_attributes.bin'),
]
TABLES = [  # (offset, source table, installed table)
    (0, 'data/tilesets/primary/general/metatile_attributes.bin', 'data/tilesets/primary/hoenn_pilot/metatile_attributes.bin'),
    (640, 'data/tilesets/secondary/petalburg/metatile_attributes.bin', 'data/tilesets/secondary/hoenn_pilot/metatile_attributes.bin'),
]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--batch', type=int, choices=range(1, 19), default=1)
    p.add_argument('--report', type=Path)
    a = p.parse_args()
    layouts_used, tables = {1: (LAYOUTS, TABLES), 2: (LAYOUTS_2, TABLES_2), 3: (LAYOUTS_3, TABLES_3), 4: (LAYOUTS_4, TABLES_4), 5: (LAYOUTS_5, TABLES_5), 6: (LAYOUTS_6, TABLES_6), 7: (LAYOUTS_7, TABLES_7), 8: (LAYOUTS_8, TABLES_8), 9: (LAYOUTS_9, TABLES_9), 10: (LAYOUTS_10, TABLES_10), 11: (LAYOUTS_11, TABLES_11), 12: (LAYOUTS_12, TABLES_12), 13: (LAYOUTS_13, TABLES_13), 14: (LAYOUTS_14, TABLES_14), 15: (LAYOUTS_15, TABLES_15), 16: (LAYOUTS_16, TABLES_16), 17: (LAYOUTS_17, TABLES_17), 18: (LAYOUTS_18, TABLES_18)}[a.batch]
    report_path = a.report or Path(f'docs/map-audits/hoenn-batch{a.batch}-attributes.json')
    names = behavior_names(a.source / 'include/constants/metatile_behaviors.h')
    layouts = {l['id']: l for l in json.loads((GAME / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in l}
    used = set()
    for lid in layouts_used:
        used |= {v & 0x3FF for (v,) in struct.iter_unpack('<H', (GAME / layouts[lid]['blockdata_filepath']).read_bytes())}
    report = []
    for offset, source, installed, *extra in tables:
        secondary, order_report = (extra[0], extra[1:]) if extra else (None, [])
        if secondary:  # only the metatiles of the layouts on this secondary tileset
            used_here = set()
            for lid in layouts_used:
                if layouts[lid]['secondary_tileset'] == secondary:
                    used_here |= {v & 0x3FF for (v,) in struct.iter_unpack('<H', (GAME / layouts[lid]['blockdata_filepath']).read_bytes())}
        else:
            used_here = used
        src = [v for (v,) in struct.iter_unpack('<H', (a.source / source).read_bytes())]
        if order_report:  # compacted table: FireRed slot i holds Emerald metatile order[i]
            order = json.loads(Path(f'docs/map-audits/hoenn-tilesets-{order_report[0]}.json').read_text(encoding='utf-8'))['metatile_order']
            src = [src[i] for i in order]
        path = GAME / installed
        if not path.exists():  # a new secondary (Rustboro): start from an all-normal table
            path.write_bytes(bytes(4 * len(src)))
        out = [v for (v,) in struct.iter_unpack('<I', path.read_bytes())]
        for index in sorted(m - offset for m in used_here if offset <= m < offset + len(out)):
            behavior, layer = src[index] & 0xFF, src[index] >> 12
            if out[index]:
                continue
            if not behavior:  # normal ground still needs its layer type (tree tops, roofs drawn over the player)
                if layer:
                    out[index] = layer << 29
                    report.append({'metatile': f'{index + offset:#05x}', 'source_behavior': 'MB_NORMAL',
                                   'attribute': f'{out[index]:#010x}', 'reason': 'layer type only'})
                continue
            name = names.get(behavior, str(behavior))
            if name not in RULES:
                raise ValueError(f'metatile {index + offset:#x}: behavior {name} needs a reviewed rule')
            value, reason = RULES[name]
            out[index] = value | layer << 29  # the layer type matters even for behaviors mapped to normal
            report.append({'metatile': f'{index + offset:#05x}', 'source_behavior': name,
                           'attribute': f'{out[index]:#010x}', 'reason': reason})
        path.write_bytes(b''.join(struct.pack('<I', v) for v in out))
    report_path.write_text(json.dumps({'layouts': layouts_used, 'entries': report}, indent=2) + '\n', encoding='utf-8')
    print(f'{sum(1 for e in report if e["attribute"] != "0x00000000")} attributes set, '
          f'{sum(1 for e in report if e["attribute"] == "0x00000000")} left normal')


if __name__ == '__main__':
    main()
