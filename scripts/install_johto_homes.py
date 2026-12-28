"""Open six Johto homes with local tips on route travel and the radio signal."""
import argparse
import json
from pathlib import Path

from install_johto_routes import RULES, SETS, install_maps, save
from region_groups import JOHTO_ROOMS


HOSTS = {
    'Route26': [('House1', 'WOMAN_2'), ('House2', 'BALDING_MAN')],
    'Route27': [('House', 'OLD_WOMAN')],
    'Route28': [('House', 'LASS')],
    'LakeOfRage': [('House1', 'OLD_MAN_1'), ('House2', 'FISHER')],
}


def install(game, hns):
    maps = game/'data/maps'
    resident = json.loads((maps/'Johto_NewBarkTown_House1/map.json').read_bytes())['object_events'][0]
    for road, hosts in HOSTS.items():
        section = json.loads((maps/f'Johto_{road}/map.json').read_bytes())['region_map_section']
        rooms = tuple(road + '_' + suffix for suffix, _ in hosts)
        install_maps(hns, game, rooms, (road,), SETS, JOHTO_ROOMS, section,
                     {**RULES, 'MB_SECRET_BASE_SPOT_RED_CAVE': (0, 'Indoor decoration')})
        for room, (_, sprite) in zip(rooms, hosts):
            path = maps/f'Johto_{room}/map.json'
            data = json.loads(path.read_bytes())
            data['object_events'] = [dict(resident, graphics_id='OBJ_EVENT_GFX_' + sprite,
                                          x=4, y=4, movement_type='MOVEMENT_TYPE_FACE_DOWN',
                                          script=data['name'] + '_Talk')]
            save(path, data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    parser.add_argument('--hns', type=Path, default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game, args.hns)
