"""Preserve the numeric door slots referenced by maps in the second Hoenn group."""
if __package__:
    from .region_groups import group_family
else:
    from region_groups import group_family
import re


def is_spring_door(warp):
    return (warp['dest_map'] == 'MAP_HOENN_LAVARIDGE_TOWN_POKEMON_CENTER_1F'
            and (warp['x'], warp['y']) == (9, 2))


def preserve_interior_warps(old, groups, warps, closed):
    destinations = {'MAP_' + re.sub(r'(?<=[a-z])(?=[A-Z])', '_', name).upper()
                    for key in group_family(groups, 'gMapGroup_HoennInteriors') for name in groups[key]}
    for index, warp in enumerate(old['warp_events']):
        target = warp['dest_map']
        if target not in destinations and not is_spring_door(warp):
            continue
        if index != len(warps):
            raise ValueError(f"{old['name']}: reinstall would shift interior slot {index}")
        warps.append(warp)
        closed.remove(target.replace('MAP_HOENN_', 'MAP_', 1))
