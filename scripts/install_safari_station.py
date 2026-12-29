"""Open the Route 121 field station and preserve the connected habitats."""
from install_chimney import GAME, SOURCE
from hoenn_public import install_buildings, person
from install_union_cave import read, write

ROOMS = [('shop', 'safarystation', ('SafariZoneEntrance',))]


def activity(key, area):
    # Preserve existing door IDs. The reserve installer appends the two inner doors.
    area['warp_events'] = area['warp_events'][2:]
    area['object_events'] = [person('SCIENTIST', 14, 9, 'SafariRelief')]
    return (GAME / 'data/maps' / area['name'] / 'scripts.inc').read_bytes().decode()


def exterior_slot(slot):
    path = GAME / 'data/maps/Hoenn_Route121/map.json'
    town = read(path)
    for warp in town['warp_events']:
        if warp['dest_map'] == 'MAP_HOENN_ROUTE121_SAFARI_ZONE_ENTRANCE':
            warp['dest_warp_id'] = slot
            write(path, town)
            break


if __name__ == '__main__':
    # Source exits 0 and 1 lead to the unopened reserve. Remap exit 2 to 0.
    exterior_slot('2')
    try:
        install_buildings(GAME, SOURCE, 'Route121', ROOMS, activity)
    finally:
        exterior_slot('0')
    if (GAME/'data/maps/Hoenn_SafariZone_South/map.json').exists():
        from install_hoenn_safari import install
        install()
