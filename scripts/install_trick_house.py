"""Install the two linked rooms of the Route 110 Trick House challenge."""
from install_chimney import GAME, SOURCE
from hoenn_public import BEHAVIORS, install_buildings, person
import struct

ROOMS = [('generic_building', 'trickentry', ('TrickHouseEntrance',)),
         ('trick_house_puzzle', 'trickmaze', ('TrickHousePuzzle1',))]


def activity(key, area):
    name = area['name']
    if key == 'TrickHouseEntrance':
        area['warp_events'][2]['y'] = 1
        area['object_events'] = [person('MAN', 8, 4, 'TrickHost')]
        # Use the hanging scroll itself as the secret door.
        tiles = GAME/f'data/layouts/{name}/map.bin'
        raw = bytearray(tiles.read_bytes())
        tile = struct.unpack_from('<H', raw, 2*(12+5))[0] & 1023
        struct.pack_into('<H', raw, 2*(12+5), tile | 0x3000)
        tiles.write_bytes(raw)
        assert tile >= 640
        path = GAME/'data/tilesets/secondary/hoenn_pilot_trickentry/metatile_attributes.bin'
        attrs = bytearray(path.read_bytes())
        attrs[(tile-640)*4] = 0x60
        path.write_bytes(attrs)
    else:
        area['warp_events'].pop()
        area['object_events'] = [person('OLD_MAN_1', 13, 2, 'TrickReward')]
    return (GAME/f'data/maps/{name}/scripts.inc').read_bytes().decode()


if __name__ == '__main__':
    BEHAVIORS['MB_TRICK_HOUSE_PUZZLE_DOOR'] = 0
    install_buildings(GAME, SOURCE, 'Route110', ROOMS, activity)
