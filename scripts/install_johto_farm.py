"""Connect both Route 39 barn doorways and the farmhouse to the Johto pilot."""
import argparse
import json
from pathlib import Path

from install_johto_routes import SETS, RULES, install_maps, reception_tiles, save
from region_groups import JOHTO_ROOMS


def install(game, hns):
    spec = ('JohtoPilotBarn', 'secondary/barn', 'secondary/johto_pilot_barn', 'NULL')
    reception_tiles(hns, game, spec)
    install_maps(hns, game, ('Route39_FarmHouse', 'Route39_Barn'), ('Route39',),
                 {**SETS, 'gTileset_Barn': spec}, JOHTO_ROOMS, 'MAPSEC_ROUTE_39', RULES)
    maps = game/'data/maps'
    route = maps/'Johto_Route39/map.json'
    street = json.loads(route.read_bytes())
    template = json.loads((maps/'Johto_NewBarkTown_House1/map.json').read_bytes())['object_events'][0]
    for room, sprite, x, y in [('FarmHouse', 'BALDING_MAN', 4, 4), ('Barn', 'LASS', 8, 12)]:
        path = maps/f'Johto_Route39_{room}/map.json'
        data = json.loads(path.read_bytes())
        data['object_events'] = [dict(template, graphics_id='OBJ_EVENT_GFX_'+sprite, x=x, y=y,
            movement_type='MOVEMENT_TYPE_FACE_DOWN', script=data['name']+'_Talk')]
        if room == 'Barn':
            # Give the right-hand entrance its own return slot.
            tiles = game/'data/layouts/Johto_Route39_Barn/map.bin'
            blocks = bytearray(tiles.read_bytes())
            offset = (18 * 17 + 9) * 2
            blocks[offset:offset+2] = blocks[offset-2:offset]
            tiles.write_bytes(blocks)
            slot, door = next((i, d) for i, d in enumerate(street['warp_events'])
                              if d['dest_map'] == data['id'] and d['x'] == 16)
            door['dest_warp_id'] = '1'
            data['warp_events'][1:] = [dict(data['warp_events'][0], x=9, dest_warp_id=str(slot))]
        save(path, data)
    save(route, street)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    parser.add_argument('--hns', type=Path, default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game, args.hns)
