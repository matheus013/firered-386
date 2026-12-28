"""Attach Pokemon Centers to the Safari gate and Mt Silver without new Fly markers."""
from pathlib import Path
import argparse
import json

from install_johto_batch1 import install_town, write_json
from region_groups import JOHTO_ROOMS


def install_center(game, town, x, y, section):
    groups_path = game/'data/maps/map_groups.json'
    groups = json.loads(groups_path.read_bytes())
    config = dict(town=town, doors=[((x, y), 'PokemonCenter_1F')], heal=(x, y+1),
                  group=JOHTO_ROOMS, section=section, shared_section=True)
    install_town(game, config, groups, {'maps': {}})
    write_json(groups_path, groups)

    scripts = game/'data/event_scripts.s'
    text = scripts.read_bytes().decode()
    line = f'\t.include "data/maps/Johto_{town}_PokemonCenter_1F/scripts.inc"\n'
    if line not in text:
        anchor = [row for row in text.splitlines(True) if 'data/maps/Johto_' in row][-1]
        scripts.write_bytes(text.replace(anchor, anchor + line, 1).encode())


def safari(game):
    install_center(game, 'SafariZoneGate', 11, 15, 'MAPSEC_ROUTE_48')


def silver(game):
    install_center(game, 'MtSilver_Outside', 25, 14, 'MAPSEC_ROUTE_28')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    args = parser.parse_args()
    safari(args.game)
    silver(args.game)
