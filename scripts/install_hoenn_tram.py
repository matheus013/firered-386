"""Link Route 112 and Mt. Chimney via paired cable-car platforms."""
import argparse
from pathlib import Path

from hoenn_public import install_buildings, person
from install_hoenn_houses import words


def station(_, area):
    name = area['name']
    lower = name.startswith('Hoenn_Route112')
    dest = 'MT_CHIMNEY' if lower else 'ROUTE112'
    area.update(region_map_section='MAPSEC_ROUTE_112' if lower else 'MAPSEC_MT_CHIMNEY', show_map_name=False,
                object_events=[person('WOMAN_2', 5, 7, name+'_Talk')])
    area['warp_events'].append(dict(x=6, y=4, elevation=3,
        dest_map='MAP_HOENN_'+dest+'_CABLE_CAR_STATION', dest_warp_id='2'))
    tip = 'Board at the end of the ramp\\nfor MT. CHIMNEY!' if lower else 'The ramp leads to the cable car\\nback to ROUTE 112.'
    return (f'{name}_MapScripts::\n\t.byte 0\n\n{name}_Talk::\n'
            f'\tmsgbox {name}_Text_Ramp, MSGBOX_NPC\n\tend\n\n'
            f'{name}_Text_Ramp::\n\t.string "{tip}$"\n')


def install(game, source):
    for exterior in ('Route112', 'MtChimney'):
        install_buildings(game, source, exterior, [('facility','tram',('CableCarStation',))], station)
    # The last panel on the boarding ramp is unique in this dedicated tileset.
    tiles = list(words((game/'data/layouts/Hoenn_CableCarStation/map.bin').read_bytes()))
    edge = tiles[4*13+6] & 1023
    assert edge >= 640 and sum((v & 1023) == edge for v in tiles) == 1
    path = game/'data/tilesets/secondary/hoenn_pilot_tram/metatile_attributes.bin'
    attrs = bytearray(path.read_bytes())
    attrs[(edge-640)*4] = 0x67  # MB_REGULAR_WARP
    path.write_bytes(attrs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    parser.add_argument('--source', type=Path, default=Path('../map-references/pokeemerald'))
    args = parser.parse_args()
    install(args.game, args.source)
