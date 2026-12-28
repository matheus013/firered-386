"""Append maps without renumbering slots stored in signed WarpData fields."""
LIMIT = 128
# SetupWarp checks the map number alone for MAP_DYNAMIC, including in ordinary groups.
MAP_LIMIT = 127
JOHTO = 'gMapGroup_Johto'
JOHTO_ROOMS = JOHTO + 'Interiors'


def group_family(groups, base):
    for key in groups['group_order']:
        if key == base or (key.startswith(base + '_') and key[len(base)+1:].isdigit()):
            yield key


def register_map(groups, base, name):
    order = groups['group_order']
    for index, key in enumerate(order):
        if name in groups[key]:
            slot = groups[key].index(name)
            if index >= LIMIT or slot >= MAP_LIMIT:
                raise ValueError(f'{name}: invalid WarpData slot')
            return index, slot
    family = list(group_family(groups, base))
    if not family or len(groups[family[-1]]) >= MAP_LIMIT:
        key = base if not family else f'{base}_{len(family)+1}'
        if len(order) >= LIMIT or key in groups:
            raise ValueError(f'{name}: cannot allocate {key}')
        order.append(key)
        groups[key] = []
    else:
        key = family[-1]
    groups[key].append(name)
    return order.index(key), len(groups[key])-1
