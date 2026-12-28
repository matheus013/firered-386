"""Open the Route 40 gate, Embedded Tower and the hidden Tohjo Falls room."""
import argparse
import json
from pathlib import Path

from install_johto_routes import RULES, SETS, install_maps, save
from region_groups import JOHTO_ROOMS


ROOMS = [
    ('Route40', 'Gate_Route40_TrainerHill_Courtyard', 'COOLTRAINER_F', 7, 2),
    ('Route47', 'EmbeddedTower', 'OLD_MAN_1', 14, 26),
    ('TohjoFalls_Cavern', 'TohjoFalls_GiovanniRoom', 'SCIENTIST', 5, 5),
]


def install(game, hns):
    maps = game/'data/maps'
    resident = json.loads((maps/'Johto_NewBarkTown_House1/map.json').read_bytes())['object_events'][0]
    sets = dict(SETS, gTileset_BurnedTower=('JohtoBurnedTower', 'secondary/burned_tower',
                                            'secondary/johto_burned_tower', 'NULL'))
    for outside, room, sprite, x, y in ROOMS:
        section = json.loads((maps/f'Johto_{outside}/map.json').read_bytes())['region_map_section']
        install_maps(hns, game, (room,), (outside,), sets, JOHTO_ROOMS, section,
                     {**RULES, 'MB_MT_PYRE_HOLE': (0, 'Stable tower floor')})
        path = maps/f'Johto_{room}/map.json'
        data = json.loads(path.read_bytes())
        data['object_events'] = [dict(resident, graphics_id='OBJ_EVENT_GFX_' + sprite,
                                      x=x, y=y, movement_type='MOVEMENT_TYPE_FACE_DOWN',
                                      script=data['name'] + '_Talk')]
        if outside == 'Route40':
            # A fresh install has no northern destination yet. Restore it below on upgrades.
            route = maps/'Johto_Route40/map.json'
            shore = json.loads(route.read_bytes())
            shore['warp_events'] = [w for w in shore['warp_events']
                                    if w['dest_map'] != data['id'] or w['dest_warp_id'] == '0']
            save(route, shore)
            data['warp_events'] = data['warp_events'][:1]
        else:
            data['music'] = 'MUS_MT_MOON'
        save(path, data)
    if (maps/'Johto_TrainerHill_Entrance/map.json').exists():
        from install_trainer_hill import install as install_hill
        install_hill(game, hns)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    parser.add_argument('--hns', type=Path, default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game, args.hns)
