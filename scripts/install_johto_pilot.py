"""Install the Johto pilot (New Bark Town, Route 29 and their six interiors) and batch 1 (Cherrygrove City,
Routes 30 and 31) from HNS_modern. Idempotent.

HNS_modern already uses FireRed's partition (640 primary tiles/metatiles, 7 primary palettes), so tiles,
palettes, metatiles and blocks are copied unchanged. Only the 16-bit Emerald-style attributes are converted
to FireRed's 32-bit format, with an explicit rule per behavior; metatiles not used by the installed maps
or borders are zeroed. Warps and connections to maps outside the pilot are dropped and the remaining
warp indices renumbered everywhere. Terrain, warps, doors and tile animation only: no events or scripts.

Art by the HNS team and the tileset artists credited in docs/CREDITS.md. HNS_modern has no license file.
"""
if __package__:
    from .region_groups import register_map
else:
    from region_groups import register_map
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
from region_tilesets import behavior_names, convert_attributes

MAPS = ['NewBarkTown', 'Route29', 'NewBarkTown_PlayersHouse_1F', 'NewBarkTown_PlayersHouse_2F',
        'NewBarkTown_House1', 'NewBarkTown_House2', 'NewBarkTown_Lab', 'Gate_Route29_Route46',
        # Johto batch 1 (exteriors; FireRed Pokemon Center and Mart from install_johto_batch1.py)
        'CherrygroveCity', 'Route30', 'Route31',
        # Johto batch 2
        'VioletCity', 'Gate_Route31_VioletCity',
        # Johto batch 3
        'Route32',
        # Johto batch 4 (Johto South primary tileset)
        'Route33', 'AzaleaTown',
        # Union Cave 1F: the way from Route 32 to Route 33 (B1F/B2F stay closed)
        'UnionCave_1F',
        # Johto batch 5: Azalea's west gate, Ilex Forest, its north gate and Route 34
        'Gate_AzaleaTown_IlexForest', 'IlexForest', 'Gate_IlexForest_Route34', 'Route34',
        # Johto batch 6
        'GoldenrodCity',
        # Johto batch 7: Route 35, the National Park gate (park closed) and Route 36 back to Violet
        'Gate_GoldenrodCity_Route35', 'Route35', 'Gate_NationalPark', 'Route36',
        # Johto batch 8 (Johto NorthWest primary for Ecruteak)
        'Route37', 'EcruteakCity',
        # Johto batch 9: Ecruteak's west gate, Routes 38/39 and Olivine City
        'Gate_EcruteakCity_Route38', 'Route38', 'Route39', 'OlivineCity',
        # Johto batch 10 (Johto NorthEast primary): Ecruteak's east gate, Route 42 and Mahogany Town
        'Gate_EcruteakCity_Route42', 'Route42', 'MahoganyTown',
        # Johto batch 11: Mahogany's north gate, Route 43 with its toll gate, and Lake of Rage
        'Gate_MahoganyTown_Route43', 'Route43', 'Gate_Route43', 'LakeOfRage',
        # Johto batch 12: Route 44 east of Mahogany (Cianwood secondary) and Route 46 north of Route 29's gate
        'Route44', 'Route46',
        # Johto batch 13: Route 45 down from Blackthorn City (Blackthorn secondary)
        'Route45', 'BlackthornCity',
        # Johto batch 14: the sea west of Olivine (Routes 40 and 41) and Cianwood City
        'Route40', 'Route41', 'CianwoodCity',
        # Johto batch 15: east of New Bark, Route 27 and Route 26 (south part, toward Victory Road)
        'Route27', 'Route26',
        # Johto batch 16: Dark Cave, both sides (Route 31, Route 46 and Route 45 entrances)
        'DarkCave_SouthSide', 'DarkCave_NorthSide',
        # Johto batch 17: Ice Path 1F (Route 44 <-> Blackthorn) and Mt. Mortar 1F, both halves (Route 42's entrances)
        'IcePath_1F', 'MtMortar_1F_South', 'MtMortar_1F_North',
        # Johto batch 18: Tohjo Falls (both Route 27 entrances) and Route 26's north half (Viridian secondary)
        'TohjoFalls_Cavern', 'Route26North']
TILESETS = {  # HNS symbol -> (FireRed name, HNS folder, FireRed folder, animation init)
    'gTileset_Johto_General': ('JohtoPilotGeneral', 'primary/johto_general', 'primary/johto_pilot_general', 'InitTilesetAnim_JohtoPilot'),
    'gTileset_NewBarkTown': ('JohtoPilotNewBarkTown', 'secondary/new_bark_town', 'secondary/johto_pilot_new_bark_town', 'NULL'),
    'gTileset_Johto_Building': ('JohtoPilotBuilding', 'primary/johto_building', 'primary/johto_pilot_building', 'NULL'),
    'gTileset_PlayersHouse': ('JohtoPilotPlayersHouse', 'secondary/players_house', 'secondary/johto_pilot_players_house', 'NULL'),
    'gTileset_House_Lab': ('JohtoPilotHouseLab', 'secondary/house_lab', 'secondary/johto_pilot_house_lab', 'NULL'),
    'gTileset_Gate_Standard': ('JohtoPilotGateStandard', 'secondary/gate_standard', 'secondary/johto_pilot_gate_standard', 'NULL'),
    'gTileset_CherrygroveCity': ('JohtoPilotCherrygroveCity', 'secondary/cherrygrove_city', 'secondary/johto_pilot_cherrygrove_city', 'NULL'),
    'gTileset_VioletCity': ('JohtoPilotVioletCity', 'secondary/violet_city', 'secondary/johto_pilot_violet_city', 'NULL'),
    'gTileset_Route32': ('JohtoPilotRoute32', 'secondary/route_32', 'secondary/johto_pilot_route32', 'NULL'),
    # HNS animates Johto South with the Johto General schedule (same tile slots).
    'gTileset_Johto_South': ('JohtoPilotSouth', 'primary/johto_south', 'primary/johto_pilot_south', 'InitTilesetAnim_JohtoPilot'),
    'gTileset_AzaleaTown': ('JohtoPilotAzaleaTown', 'secondary/azalea_town', 'secondary/johto_pilot_azalea_town', 'NULL'),
    'gTileset_Cave_Default': ('JohtoPilotCave', 'secondary/cave_default', 'secondary/johto_pilot_cave', 'NULL'),
    'gTileset_IlexForest': ('JohtoPilotIlexForest', 'secondary/ilex_forest', 'secondary/johto_pilot_ilex_forest', 'NULL'),
    'gTileset_Goldenrod': ('JohtoPilotGoldenrod', 'secondary/goldenrod', 'secondary/johto_pilot_goldenrod', 'NULL'),
    'gTileset_Johto_NorthWest': ('JohtoPilotNorthWest', 'primary/johto_north_west', 'primary/johto_pilot_north_west', 'InitTilesetAnim_JohtoPilot'),
    'gTileset_Ecruteak_City': ('JohtoPilotEcruteakCity', 'secondary/ecruteak_city', 'secondary/johto_pilot_ecruteak_city', 'NULL'),
    'gTileset_Route38_Farmland': ('JohtoPilotRoute38Farmland', 'secondary/route38_farmland', 'secondary/johto_pilot_route38_farmland', 'NULL'),
    'gTileset_OlivineCity': ('JohtoPilotOlivineCity', 'secondary/olivine_city', 'secondary/johto_pilot_olivine_city', 'NULL'),
    # HNS animates Johto NorthEast with the Johto General schedule too.
    'gTileset_Johto_NorthEast': ('JohtoPilotNorthEast', 'primary/johto_north_east', 'primary/johto_pilot_north_east', 'InitTilesetAnim_JohtoPilot'),
    'gTileset_MahoganyTown': ('JohtoPilotMahoganyTown', 'secondary/mahogany_town', 'secondary/johto_pilot_mahogany_town', 'NULL'),
    'gTileset_CianwoodCity': ('JohtoPilotCianwoodCity', 'secondary/cianwood_city', 'secondary/johto_pilot_cianwood_city', 'NULL'),
    'gTileset_Blackthorn': ('JohtoPilotBlackthorn', 'secondary/blackthorn', 'secondary/johto_pilot_blackthorn', 'NULL'),
    'gTileset_Cave_Ice': ('JohtoPilotCaveIce', 'secondary/cave_ice', 'secondary/johto_pilot_cave_ice', 'NULL'),
    'gTileset_Cave_Gray': ('JohtoPilotCaveGray', 'secondary/cave_gray', 'secondary/johto_pilot_cave_gray', 'NULL'),
    'gTileset_ViridianCity': ('JohtoPilotViridianCity', 'secondary/viridian_city', 'secondary/johto_pilot_viridian_city', 'NULL'),
}
# FireRed attribute without layer bits: behavior | terrain << 9 | encounter << 24, taken from the pattern
# FireRed's own tilesets use most for that behavior.
RULES = {
    'MB_NORMAL': (0x00000000, 'normal'),
    'MB_TALL_GRASS': (0x01000202, 'tall grass, grass terrain, land encounters'),
    'MB_LONG_GRASS': (0x01000202, 'FireRed has no long grass; tall grass with land encounters'),
    'MB_LONG_GRASS_SOUTH_EDGE': (0x01000202, 'FireRed has no long grass; tall grass with land encounters'),
    'MB_OCEAN_WATER': (0x02000415, 'ocean water, water terrain, water encounters'),
    'MB_POND_WATER': (0x02000410, 'pond water, water terrain, water encounters'),
    'MB_SHALLOW_WATER': (0x00000017, 'same name (walkable, splash)'),
    'MB_INTERIOR_DEEP_WATER': (0x02000410, 'FireRed has no interior deep water; surfable pond water like the tiles around it'),
    'MB_WEST_ARROW_WARP': (0x00000063, 'same name (Route 31 -> Violet gate)'),
    'MB_EAST_ARROW_WARP': (0x00000062, 'same name (Violet -> Route 31 gate)'),
    'MB_NORTH_ARROW_WARP': (0x00000064, 'same name (Route 37 <-> Ecruteak)'),
    'MB_MOUNTAIN_TERRAIN': (0x00000000, 'HNS only picks the battle background with it; FireRed: normal'),
    'MB_LADDER': (0x00000061, 'same name (Slowpoke Well entrance; its warp is dropped)'),
    'MB_CAVE': (0x01000008, 'cave floor with land encounters, as in FireRed caves'),
    'MB_FOOTPRINTS': (0x00000021, 'FireRed has no MB_FOOTPRINTS; MB_SAND leaves the same prints'),
    'MB_UNUSED_BRIDGE': (0x00000000, 'HNS: water encounters under a bridge; one Goldenrod tile, normal here'),
    'MB_SAND': (0x00000021, 'same name'),
    'MB_JUMP_EAST': (0x00000038, 'same name'), 'MB_JUMP_WEST': (0x00000039, 'same name'),
    'MB_JUMP_SOUTH': (0x0000003B, 'same name'),
    'MB_ROCK_STAIRS': (0x0000002A, 'same name'),
    'MB_IMPASSABLE_EAST': (0x00000030, 'same name'), 'MB_IMPASSABLE_WEST': (0x00000031, 'same name'),
    'MB_IMPASSABLE_NORTH': (0x00000032, 'same name'), 'MB_IMPASSABLE_SOUTH': (0x00000033, 'same name'),
    'MB_COUNTER': (0x00000080, 'same name'), 'MB_BOOKSHELF': (0x00000081, 'same name'),
    'MB_PC': (0x00000083, 'same name'), 'MB_TELEVISION': (0x00000086, 'same name'),
    'MB_SOUTH_ARROW_WARP': (0x00000065, 'same name'),
    'MB_UP_RIGHT_STAIR_WARP': (0x0000006C, 'same name (FireRed-style stairs)'),
    'MB_DOWN_LEFT_STAIR_WARP': (0x0000006F, 'same name (FireRed-style stairs)'),
    'MB_ANIMATED_DOOR': (0x00000069, 'FR MB_WARP_DOOR; door graphics registered for the New Bark pair'),
    'MB_NON_ANIMATED_DOOR': (0x00000060, 'FR MB_CAVE_DOOR, accepted by MetatileBehavior_IsNonAnimDoor'),
    'MB_SHORT_GRASS': (0x00000000, 'FireRed has no short grass (only a walking visual effect in HNS)'),
    'MB_HEADBUTT_TREE': (0x00000000, 'FireRed has no Headbutt; trees keep their collision'),
    'MB_HOLDS_SMALL_DECORATION': (0x00000000, 'secret-base slot, absent from FireRed'),
    'MB_HOLDS_LARGE_DECORATION': (0x00000000, 'secret-base slot, absent from FireRed'),
    'MB_SECRET_BASE_SPOT_TREE_RIGHT': (0x00000000, 'secret-base spot, absent from FireRed'),
    'MB_UNUSED_81': (0x00000000, 'no code uses it in HNS'),
    'MB_SLOT_MACHINE': (0x00000000, 'no code uses it in HNS'),
    'MB_SEAWEED_NO_SURFACING': (0x00000000, 'one Mahogany Pokemon Center roof tile (blocked cell); normal here'),
    'MB_BRIDGE_OVER_OCEAN': (0x00000000, 'Route 44 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_DEEP_WATER': (0x02000412, 'same name (Route 41, Cianwood): surfable, water terrain, water encounters'),
    'MB_WATER_SOUTH_ARROW_WARP': (0x02000415, 'FireRed has no water arrow warp; ocean water (Route 40 <-> 41 also connect)'),
    'MB_WATER_NORTH_ARROW_WARP': (0x02000415, 'FireRed has no water arrow warp; ocean water (Route 40 <-> 41 also connect)'),
    'MB_CABLE_BOX_RESULTS_1': (0x00000000, 'one Cianwood decoration tile; no FireRed behavior'),
    'MB_BRIDGE_OVER_POND_MED': (0x00000000, 'Route 27 bridge; FireRed has no bridge behavior (elevation and collision stay)'),
    'MB_ICE': (0x01000023, 'same name (Ice Path slides, as in Seafoam), with land encounters like the cave floor'),
    'MB_MOUNTAIN_TOP': (0x0000000C, 'same name'),
    'MB_NORTHWARD_CURRENT': (0x02000452, 'same name (water current), water terrain and encounters'),
    'MB_WATERFALL': (0x02000413, 'same name (Waterfall), water terrain and encounters'),
    'MB_SIDEWAYS_STAIRS_LEFT_SIDE_TOP': (0x00000000, 'FireRed has no sideways stairs; walks straight'),
}
MUSIC = {'MUS_HG_NEW_BARK': 'MUS_PALLET', 'MUS_HG_ROUTE29': 'MUS_ROUTE1', 'MUS_HG_ELM_LAB': 'MUS_OAK_LAB',
         'MUS_HG_CHERRYGROVE': 'MUS_VERMILLION', 'MUS_HG_ROUTE30': 'MUS_ROUTE24',
         'MUS_HG_VIOLET': 'MUS_FUCHSIA', 'MUS_HG_AZALEA': 'MUS_CINNABAR', 'MUS_HG_UNION_CAVE': 'MUS_MT_MOON', 'MUS_HG_ROUTE34': 'MUS_ROUTE11',
         'MUS_HG_GOLDENROD': 'MUS_CELADON', 'MUS_HG_ECRUTEAK': 'MUS_LAVENDER', 'MUS_HG_ROUTE38': 'MUS_ROUTE3', 'MUS_HG_ROUTE42': 'MUS_ROUTE11',
         'MUS_HG_CIANWOOD': 'MUS_CINNABAR', 'MUS_HG_ROUTE26': 'MUS_ROUTE24',
         'MUS_HG_ICE_PATH': 'MUS_MT_MOON'}
DOORS = [  # metatile, HNS door image, FireRed name, palette (all 8 entries), sound, secondary tileset
    (0x2CB, 'cerulean.png', 'new_bark_blue', 7, 'DOOR_SOUND_NORMAL', 'NewBarkTown'),
    (0x309, 'NewBarkTown_Door_Yellow.png', 'new_bark_yellow', 5, 'DOOR_SOUND_NORMAL', 'NewBarkTown'),
    # METATILE_Johto_General_Door_Sliding: Cherrygrove's Pokemon Center and Mart (HNS sDoorAnimPalettes_PokeCenter)
    (0x062, 'johtopokecenter.png', 'sliding', 3, 'DOOR_SOUND_SLIDING', ('CherrygroveCity', 'VioletCity', 'Route32', 'AzaleaTown', 'Goldenrod', 'Ecruteak_City', 'OlivineCity', 'MahoganyTown', 'Blackthorn', 'CianwoodCity')),
    # METATILE_Johto_General_Door_Gym: Goldenrod's Dept. Store door (HNS sDoorAnimPalettes_Gym)
    (0x15B, 'johtogym.png', 'gym', 3, 'DOOR_SOUND_SLIDING', ('Goldenrod',)),
    # METATILE_61_azalea_Azalea: Mahogany's shop door (HNS looks doors up by metatile only; Azalea image and palette)
    (0x2A2, 'NewBarkTown_Door_Yellow.png', 'mahogany_shop', 5, 'DOOR_SOUND_NORMAL', 'MahoganyTown'),
    # METATILE_CianwoodSafariGate_Cianwood: Cianwood's pharmacy door (HNS sDoorAnimTiles_Cianwood, palette 11)
    (0x29A, 'cianwood.png', 'cianwood_pharmacy', 11, 'DOOR_SOUND_NORMAL', 'CianwoodCity'),
]
DOOR_TABLES = {'NewBarkTown': 'sJohtoPilotDoors', 'CherrygroveCity': 'sJohtoPilotDoors_Cherrygrove',
               'VioletCity': 'sJohtoPilotDoors_Violet', 'Route32': 'sJohtoPilotDoors_Route32',
               'AzaleaTown': 'sJohtoPilotDoors_Azalea', 'Goldenrod': 'sJohtoPilotDoors_Goldenrod',
               'Ecruteak_City': 'sJohtoPilotDoors_Ecruteak', 'OlivineCity': 'sJohtoPilotDoors_Olivine',
               'MahoganyTown': 'sJohtoPilotDoors_Mahogany', 'Blackthorn': 'sJohtoPilotDoors_Blackthorn',
               'CianwoodCity': 'sJohtoPilotDoors_Cianwood'}
DOOR_PRIMARY = {'AzaleaTown': 'gTileset_Johto_South', 'Ecruteak_City': 'gTileset_Johto_NorthWest',
                'MahoganyTown': 'gTileset_Johto_NorthEast', 'Blackthorn': 'gTileset_Johto_NorthEast',
                'CianwoodCity': 'gTileset_Johto_NorthEast'}  # pairs on another primary than Johto General
# HNS ids without the usual word split; install_johto_batch1.py names the town interiors after the map name.
MAP_ID_FIX = {'MahoganyTown': 'MAP_JOHTO_MAHOGANY_TOWN'}
MARK = '// Johto pilot (scripts/install_johto_pilot.py)'


def target_map(name):
    return 'Johto_' + name


def append_once(path, blocks):
    """Append the pilot blocks under MARK; on a rerun, append only the blocks whose first symbol is missing
    (tilesets added by a later batch)."""
    content = path.read_text(encoding='utf-8')
    if MARK not in content:
        path.write_text(content.rstrip('\n') + '\n\n' + MARK + '\n' + '\n'.join(blocks), encoding='utf-8', newline='\n')
        return
    missing = [b for b in blocks if re.search(r'\b(g\w+)\b', b)[1] not in content]
    if missing:
        path.write_text(content.rstrip('\n') + '\n' + '\n'.join(missing), encoding='utf-8', newline='\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hns', type=Path, required=True)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    a = p.parse_args()
    h, g = a.hns, a.game
    names = behavior_names(h / 'include/constants/metatile_behaviors.h')
    layouts = {l['id']: l for l in json.loads((h / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in l}
    headers = {m: json.loads((h / f'data/maps/{m}/map.json').read_text()) for m in MAPS}
    source_ids = {headers[m]['id']: m for m in MAPS}
    map_constant = {m: MAP_ID_FIX.get(m, 'MAP_JOHTO_' + headers[m]['id'][len('MAP_'):]) for m in MAPS}

    # Warps that leave the pilot are dropped; build old -> new index per map before rewriting destinations.
    kept, renumber, dropped = {}, {}, []
    for m in MAPS:
        kept[m], renumber[m] = [], {}
        for i, w in enumerate(headers[m]['warp_events']):
            if w['dest_map'] in source_ids:
                renumber[m][i] = len(kept[m])
                kept[m].append(w)
            else:
                dropped.append({'map': m, 'index': i, 'x': w['x'], 'y': w['y'], 'destination': w['dest_map']})

    # Used metatiles per tileset, from the blocks and borders actually installed.
    used = {s: set() for s in TILESETS}
    for m in MAPS:
        layout = layouts[headers[m]['layout']]
        for f in ('blockdata_filepath', 'border_filepath'):
            for (v,) in struct.iter_unpack('<H', (h / layout[f]).read_bytes()):
                tile = v & 0x3FF
                symbol = layout['primary_tileset'] if tile < 640 else layout['secondary_tileset']
                used[symbol].add(tile if tile < 640 else tile - 640)

    report = {'status': 'JOHTO_PILOT_INSTALLED', 'source': 'resetes12/HNS_modern', 'tilesets': {}, 'dropped_warps': dropped,
              'behavior_rules': {k: {'firered_attribute': hex(v), 'reason': r} for k, (v, r) in RULES.items()}}
    graphics, metatiles, tileset_headers = [], [], []
    # Check every used behavior has a rule before touching the installed tilesets: a missing rule used to
    # stop the run after the folders were already deleted.
    missing = sorted({f'{symbol}: {names.get(v & 255) or v & 255}'
                      for symbol, (_n, src, _d, _a) in TILESETS.items()
                      for index in used[symbol]
                      for v in [struct.unpack_from('<H', (h / 'data/tilesets' / src / 'metatile_attributes.bin').read_bytes(), index * 2)[0]]
                      if names.get(v & 255) not in RULES})
    if missing:
        raise ValueError('behaviors require review (nothing installed): ' + ', '.join(missing))
    songs = sorted({headers[m]['music'] for m in MAPS if headers[m]['music'].startswith('MUS_HG_') and headers[m]['music'] not in MUSIC})
    if songs:  # HNS-only songs do not exist in FireRed: the ROM would not link
        raise ValueError('songs need a FireRed mapping in MUSIC (nothing installed): ' + ', '.join(songs))
    for symbol, (name, src, dst, anim) in TILESETS.items():
        source, target = h / 'data/tilesets' / src, g / 'data/tilesets' / dst
        if target.exists():
            shutil.rmtree(target)
        (target / 'palettes').mkdir(parents=True)
        shutil.copyfile(source / 'tiles.png', target / 'tiles.png')
        shutil.copyfile(source / 'metatiles.bin', target / 'metatiles.bin')
        # HNS ships 16 palettes for primaries and 13 for secondaries; FireRed loads at most slots 0-12.
        palettes = sorted(int(f.stem) for f in (source / 'palettes').glob('*.pal') if f.stem.isdigit())  # Violet also ships bellchime_12.pal (an animation palette)
        if palettes != list(range(len(palettes))) or len(palettes) < 13:
            raise ValueError(f'{symbol}: unexpected palette files {palettes}')
        for i in palettes:
            shutil.copyfile(source / f'palettes/{i:02}.pal', target / f'palettes/{i:02}.pal')
        raw = (source / 'metatile_attributes.bin').read_bytes()
        out, behaviors = bytearray(len(raw) * 2), {}
        for index in sorted(used[symbol]):
            value = struct.unpack_from('<H', raw, index * 2)[0]
            behavior = names.get(value & 255)
            if behavior not in RULES:
                raise ValueError(f'{symbol}: behavior requires review: {behavior or value & 255}')
            out[index * 4:index * 4 + 4] = convert_attributes(struct.pack('<H', value), {value & 255: RULES[behavior][0]})
            behaviors[behavior] = behaviors.get(behavior, 0) + 1
        (target / 'metatile_attributes.bin').write_bytes(out)
        report['tilesets'][symbol] = {'firered': 'gTileset_' + name, 'metatiles_converted': len(used[symbol]), 'behaviors': behaviors,
                                      'sha256': {f: hashlib.sha256((target / f).read_bytes()).hexdigest()
                                                 for f in ('tiles.png', 'metatiles.bin', 'metatile_attributes.bin')}}
        base = f'data/tilesets/{dst}'
        graphics.append(f'const u32 gTilesetTiles_{name}[] = INCBIN_U32("{base}/tiles.4bpp.lz");\n'
                        f'const u16 gTilesetPalettes_{name}[][16] = {{\n'
                        + ''.join(f'    INCBIN_U16("{base}/palettes/{i:02}.gbapal"),\n' for i in palettes) + '};\n')
        metatiles.append(f'const u16 gMetatiles_{name}[] = INCBIN_U16("{base}/metatiles.bin");\n'
                         f'const u32 gMetatileAttributes_{name}[] = INCBIN_U32("{base}/metatile_attributes.bin");\n')
        tileset_headers.append(f'const struct Tileset gTileset_{name} =\n{{\n    .isCompressed = TRUE,\n'
                               f'    .isSecondary = {"FALSE" if src.startswith("primary") else "TRUE"},\n'
                               f'    .tiles = gTilesetTiles_{name},\n    .palettes = gTilesetPalettes_{name},\n'
                               f'    .metatiles = gMetatiles_{name},\n    .metatileAttributes = gMetatileAttributes_{name},\n'
                               f'    .callback = {anim},\n}};\n')
    append_once(g / 'src/data/tilesets/graphics.h', graphics)
    append_once(g / 'src/data/tilesets/metatiles.h', metatiles)
    append_once(g / 'src/data/tilesets/headers.h', tileset_headers)

    # Tile animation: the two HNS Johto General animations whose tiles the pilot uses (sand/water edge, flowers).
    anim_dir = g / 'data/tilesets/primary/johto_pilot_general/anim'
    for folder, count in (('flower', 5), ('water_current_landwatersedge', 8)):
        (anim_dir / folder).mkdir(parents=True, exist_ok=True)
        for i in range(count):
            shutil.copyfile(h / f'data/tilesets/primary/johto_general/anim/{folder}/{i}.png', anim_dir / folder / f'{i}.png')
    base = 'data/tilesets/primary/johto_pilot_general/anim'
    (g / 'src/data/tilesets/johto_pilot_anims.h').write_text(
        '// Johto pilot (New Bark Town, Route 29). Source: HNS_modern TilesetAnim_JohtoGeneral, same schedule.\n'
        + ''.join(f'static const u16 sJohtoFlower{i}[] = INCBIN_U16("{base}/flower/{i}.4bpp");\n' for i in range(5))
        + ''.join(f'static const u16 sJohtoWater{i}[] = INCBIN_U16("{base}/water_current_landwatersedge/{i}.4bpp");\n' for i in range(8))
        + 'static const u16 *const sJohtoFlower[] = {' + ', '.join(f'sJohtoFlower{i}' for i in range(5)) + '};\n'
        + 'static const u16 *const sJohtoWater[] = {' + ', '.join(f'sJohtoWater{i}' for i in range(8)) + '};\n'
        + 'static void TilesetAnim_JohtoPilot(u16 timer)\n{\n'
        + '    // Sand/water edge: first 18 tiles of each water frame. The HNS land/water edge animation is disabled\n'
        + '    // and its waterfall tiles are not used by the pilot maps.\n'
        + '    if (timer % 16 == 0)\n'
        + '        AppendTilesetAnimToBuffer(sJohtoWater[(timer / 16) % ARRAY_COUNT(sJohtoWater)], (u16 *)(BG_VRAM + TILE_OFFSET_4BPP(416)), 18 * TILE_SIZE_4BPP);\n'
        + '    if (timer % 16 == 2)\n'
        + '        AppendTilesetAnimToBuffer(sJohtoFlower[(timer >> 4) % ARRAY_COUNT(sJohtoFlower)], (u16 *)(BG_VRAM + TILE_OFFSET_4BPP(508)), 4 * TILE_SIZE_4BPP);\n'
        + '}\n\nvoid InitTilesetAnim_JohtoPilot(void)\n{\n    sPrimaryTilesetAnimCounter = 0;\n'
        + '    sPrimaryTilesetAnimCounterMax = 256;\n    sPrimaryTilesetAnimCallback = TilesetAnim_JohtoPilot;\n}\n',
        encoding='utf-8', newline='\n')
    anims_c = g / 'src/tileset_anims.c'
    if '#include "data/tilesets/johto_pilot_anims.h"' not in anims_c.read_text(encoding='utf-8'):
        anims_c.write_text(anims_c.read_text(encoding='utf-8').rstrip('\n') + '\n#include "data/tilesets/johto_pilot_anims.h"\n', encoding='utf-8', newline='\n')
    anims_h = g / 'include/tileset_anims.h'
    text = anims_h.read_text(encoding='utf-8')
    if 'InitTilesetAnim_JohtoPilot' not in text:
        anims_h.write_text(text.replace('#endif // GUARD_TILESET_ANIMS_H', 'void InitTilesetAnim_JohtoPilot(void);\n\n#endif // GUARD_TILESET_ANIMS_H'), encoding='utf-8', newline='\n')

    # Doors of the New Bark pair, same 1x1 frame layout in both engines.
    (g / 'graphics/door_anims/johto').mkdir(parents=True, exist_ok=True)
    lines = ['// Johto pilot doors. Source: HNS_modern src/field_door.c (blue reuses its cerulean.png).']
    for metatile, image, name, pal, _sound, _pair in DOORS:
        shutil.copyfile(h / 'graphics/door_anims' / image, g / f'graphics/door_anims/johto/{name}.png')
        lines.append(f'static const u8 sJohtoDoorTiles_{name}[] = INCBIN_U8("graphics/door_anims/johto/{name}.4bpp");')
        lines.append(f'static const u8 sJohtoDoorPalettes_{name}[] = {{{", ".join([str(pal)] * 8)}}};')
    # One table per tileset pair: FireRed looks doors up by the exact (primary, secondary) pair.
    for pair, table in DOOR_TABLES.items():
        lines.append(f'static const struct DoorGraphics {table}[] = {{')
        lines += [f'    {{{hex(m).upper().replace("X", "x")}, {snd}, DOOR_SIZE_1x1, sJohtoDoorTiles_{n}, sJohtoDoorPalettes_{n}}},'
                  for m, _, n, _, snd, p in DOORS if pair in (p if isinstance(p, tuple) else (p,))]
        lines += ['    {}', '};']
    (g / 'src/data/johto_pilot_doors.h').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    doors = g / 'src/data/door_tilesets.h'
    text = doors.read_text(encoding='utf-8')
    if 'sJohtoPilotDoors' not in text:
        text = text.replace('#include "hoenn_pilot_doors.h"\n', '#include "hoenn_pilot_doors.h"\nextern const struct Tileset gTileset_JohtoPilotGeneral;\n'
                            'extern const struct Tileset gTileset_JohtoPilotNewBarkTown;\n#include "johto_pilot_doors.h"\n')
        text = text.replace('    {NULL, NULL, NULL}', '    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotNewBarkTown, sJohtoPilotDoors},\n    {NULL, NULL, NULL}')
    for pair, table in DOOR_TABLES.items():  # later batches: one binding per secondary tileset
        if pair == 'NewBarkTown' or f' {table}}}' in text:
            continue
        secondary = 'gTileset_' + TILESETS['gTileset_' + pair][0]
        primary = 'gTileset_' + TILESETS[DOOR_PRIMARY.get(pair, 'gTileset_Johto_General')][0]
        declare = ''.join(f'extern const struct Tileset {t};\n' for t in (primary, secondary) if f'extern const struct Tileset {t};' not in text)
        text = text.replace('#include "johto_pilot_doors.h"\n', declare + '#include "johto_pilot_doors.h"\n')
        text = text.replace('    {NULL, NULL, NULL}', f'    {{&{primary}, &{secondary}, {table}}},\n    {{NULL, NULL, NULL}}')
    doors.write_text(text, encoding='utf-8', newline='\n')

    # Layouts, maps, group 44, script includes.
    layouts_path = g / 'data/layouts/layouts.json'
    fr_layouts = json.loads(layouts_path.read_text(encoding='utf-8'))
    known = {l.get('id') for l in fr_layouts['layouts']}
    groups_path = g / 'data/maps/map_groups.json'
    groups = json.loads(groups_path.read_text(encoding='utf-8'))
    for m in MAPS:
        register_map(groups, 'gMapGroup_Johto', target_map(m))
    scripts_path = g / 'data/event_scripts.s'
    scripts = scripts_path.read_text(encoding='utf-8')
    for m in MAPS:
        header, layout = headers[m], layouts[headers[m]['layout']]
        name = target_map(m)
        layout_id = 'LAYOUT_JOHTO_' + header['layout'][len('LAYOUT_'):]
        (g / f'data/layouts/{name}').mkdir(parents=True, exist_ok=True)
        blocks = bytearray((h / layout['blockdata_filepath']).read_bytes())
        # Water arrow warps are regular Surf tiles here. Open the nine lanes
        # behind both arrows so riders can reach the actual map connection.
        if m in ('Route40', 'Route41'):
            x, y, expected = (12, 61, 0x052B) if m == 'Route40' else (37, 11, 0x06BE)
            for col in range(x, x + 9):
                offset = (layout['width'] * y + col) * 2
                if struct.unpack_from('<H', blocks, offset)[0] != expected:
                    raise ValueError(f'Unexpected water barrier in {m} at {col}, {y}')
                struct.pack_into('<H', blocks, offset, 0x112B)
        (g / f'data/layouts/{name}/map.bin').write_bytes(blocks)
        shutil.copyfile(h / layout['border_filepath'], g / f'data/layouts/{name}/border.bin')
        if layout_id not in known:
            fr_layouts['layouts'].append({
                'id': layout_id, 'name': name + '_Layout', 'width': layout['width'], 'height': layout['height'],
                'border_width': 2, 'border_height': 2,
                'primary_tileset': 'gTileset_' + TILESETS[layout['primary_tileset']][0],
                'secondary_tileset': 'gTileset_' + TILESETS[layout['secondary_tileset']][0],
                'border_filepath': f'data/layouts/{name}/border.bin', 'blockdata_filepath': f'data/layouts/{name}/map.bin'})
        warps = [{'x': w['x'], 'y': w['y'], 'elevation': w['elevation'], 'dest_map': map_constant[source_ids[w['dest_map']]],
                  'dest_warp_id': str(renumber[source_ids[w['dest_map']]][int(w['dest_warp_id'])])} for w in kept[m]]
        connections = [{'map': map_constant[source_ids[c['map']]], 'offset': c['offset'], 'direction': c['direction']}
                       for c in header.get('connections') or [] if c['map'] in source_ids]
        out = {'id': map_constant[m], 'name': name, 'layout': layout_id,
               'music': MUSIC.get(header['music'], header['music']),
               # Johto sections are appended to FireRed's list (JOHTO_MAPSEC_START); same names as HNS.
               'region_map_section': header['region_map_section'],
               'requires_flash': header['requires_flash'], 'weather': header['weather'],
               'map_type': 'MAP_TYPE_INDOOR' if header['map_type'] == 'MAP_TYPE_NONE' else header['map_type'],
               'allow_cycling': header['allow_cycling'], 'allow_escaping': header['allow_escaping'],
               'allow_running': header['allow_running'], 'show_map_name': header['show_map_name'], 'floor_number': 0,
               'battle_scene': header['battle_scene'], 'connections': connections or None,
               'object_events': [], 'warp_events': warps, 'coord_events': [], 'bg_events': []}
        # Events come from install_pilot_events.py; a rerun of this installer keeps them.
        if (g / f'data/maps/{name}/map.json').exists():
            previous = json.loads((g / f'data/maps/{name}/map.json').read_text(encoding='utf-8'))
            # Residential doors are installed after the base towns. Keep the local
            # door order, including any Center, Mart and side gate before a house.
            if any(w['dest_map'].startswith(map_constant[m] + '_HOUSE')
                   or w['dest_map'] == 'MAP_JOHTO_ROUTE30_MR_POKEMONS_HOUSE'
                   for w in previous['warp_events']):
                active = {w['dest_map'] for w in out['warp_events']}
                for slot, door in enumerate(previous['warp_events']):
                    if door['dest_map'] not in active:
                        out['warp_events'].insert(slot, door)
            for key in ('object_events', 'coord_events', 'bg_events'):
                out[key] = previous.get(key) or []
        (g / f'data/maps/{name}').mkdir(parents=True, exist_ok=True)
        (g / f'data/maps/{name}/map.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
        if not (g / f'data/maps/{name}/scripts.inc').exists(): (g / f'data/maps/{name}/scripts.inc').write_text(
            f'@ Terrain-only pilot. HNS events are not imported.\n{name}_MapScripts::\n\t.byte 0\n', encoding='utf-8', newline='\n')
        if connections and name not in groups['connections_include_order']:
            groups['connections_include_order'].append(name)
        line = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in scripts:
            last = max((l for l in scripts.splitlines(True) if l.startswith('\t.include "data/maps/Hoenn_') or l.startswith('\t.include "data/maps/Johto_')),
                       key=scripts.index)
            scripts = scripts.replace(last, last + line, 1)
    layouts_path.write_text(json.dumps(fr_layouts, indent=2) + '\n', encoding='utf-8', newline='\n')
    groups_path.write_text(json.dumps(groups, indent=2) + '\n', encoding='utf-8', newline='\n')
    scripts_path.write_text(scripts, encoding='utf-8', newline='\n')
    report['maps'] = {target_map(m): {'id': map_constant[m], 'number': i} for i, m in enumerate(MAPS)}
    a.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('gMapGroup_Johto =', groups['gMapGroup_Johto'], '| dropped warps:', len(dropped))


if __name__ == '__main__':
    main()
