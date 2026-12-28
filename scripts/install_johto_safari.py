"""Connect Route 48 through the Johto Safari gate to six habitat maps."""
import argparse
import install_johto_route_centers
from pathlib import Path

from install_johto_routes import RULES, SETS, reception_tiles, install_maps
from region_groups import JOHTO_ROOMS

AREAS = ('SafariZoneGate', 'SafariZoneGate_SafariZoneEntrance', 'SafariZone_Enterance',
         'SafariZone_Low_Mid', 'SafariZone_Low_Left', 'SafariZone_Low_Right',
         'SafariZone_Top_Mid', 'SafariZone_Top_Left', 'SafariZone_Top_Right')
NEW = {
    'gTileset_SafariZoneJohto': ('JohtoPilotSafari', 'secondary/safari_zone_johto',
                                'secondary/johto_pilot_safari', 'NULL'),
    'gTileset_SafariZone_Entrance': ('JohtoPilotSafariGate', 'secondary/safari_zone_entrance',
                                    'secondary/johto_pilot_safari_gate', 'NULL'),
}
WHIRL = ('JohtoWhirlIslands', 'secondary/whirl_islands', 'secondary/johto_whirl_islands', 'NULL')


def install(game, hns):
    for spec in NEW.values():
        reception_tiles(hns, game, spec)
    sets = {**SETS, **NEW, 'gTileset_WhirlIslands': WHIRL}
    rules = {**RULES, 'MB_POKEBLOCK_FEEDER': (0, 'decorative feeder')}
    install_maps(hns, game, AREAS, ('Route48',), sets, JOHTO_ROOMS, 'MAPSEC_ROUTE_48', rules)
    install_johto_route_centers.safari(game)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    parser.add_argument('--hns', type=Path, default=Path('../map-references/HNS_modern'))
    args = parser.parse_args()
    install(args.game, args.hns)
