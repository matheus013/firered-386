"""Build single-cell inputs from Dewford's east shore to the Slateport Center door."""
from collections import deque
import struct

from region_water_cases import coastal_grid


def _walk(cells, start, goal):
    """Shortest cardinal path. Each entry names the input and its destination."""
    if start not in cells or goal not in cells:
        raise ValueError(f'Blocked endpoint between {start} and {goal}')
    queue = deque([start])
    previous = {start: None}
    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break
        for key, cell in (('RIGHT', (x + 1, y)), ('UP', (x, y - 1)),
                          ('LEFT', (x - 1, y)), ('DOWN', (x, y + 1))):
            if cell in cells and cell not in previous:
                previous[cell] = (key, (x, y))
                queue.append(cell)
    if goal not in previous:
        raise ValueError(f'No clear path between {start} and {goal}')
    path = []
    cell = goal
    while cell != start:
        key, parent = previous[cell]
        path.append((key, cell))
        cell = parent
    return reversed(path)


def dewford_path(game, layouts, tilesets, *, centers=False, active=False):
    """Yield a list of (key, mode, map ID, x, y, surfing) after each input."""
    maps = ['DewfordTown', 'Route107', 'Route108', 'Route109', 'SlateportCity']
    grids = [coastal_grid(game, layouts, tilesets, 'Hoenn_' + name) for name in maps]
    if active:
        # Leave room for the swimmer approaching from the north on Route 107
        # and bypass the three intersecting trainer sightlines on Route 109.
        grids[1][3].discard((16, 9))
        grids[3][4].difference_update((x, 13) for x in range(17, 25))
    for header, width, _, water, land in grids:
        # The beach chairs on Route 109 have zero collision bits but elevation 4.
        # Stay on the ground plane (3) or neutral tiles (0) after landing.
        blocks = (game / layouts[header['layout']]['blockdata_filepath']).read_bytes()
        for index, (block,) in enumerate(struct.iter_unpack('<H', blocks)):
            if block >> 12 not in (0, 3):
                land.discard((index % width, index // width))
        for obj in header['object_events']:
            if not obj['movement_type'].startswith(('MOVEMENT_TYPE_WANDER', 'MOVEMENT_TYPE_WALK_SEQUENCE')):
                continue
            rx, ry = obj['movement_range_x'], obj['movement_range_y']
            for x in range(obj['x'] - rx, obj['x'] + rx + 1):
                for y in range(obj['y'] - ry, obj['y'] + ry + 1):
                    water.discard((x, y))
                    land.discard((x, y))
    result = []

    def traverse(index, start, goal, surfing):
        header, _, _, water, land = grids[index]
        for key, (x, y) in _walk(water if surfing else land, start, goal):
            result.append((key, 'POS', header['id'], x, y, surfing))

    def cross(index, direction, origin, target, surfing):
        header, width, _, _, _ = grids[index]
        dest, _, height, _, _ = grids[index + 1]
        reverse = {'right': 'left', 'up': 'down'}[direction]
        offset = next(c['offset'] for c in header['connections']
                      if c['direction'] == direction and c['map'] == dest['id'])
        if not any(c['direction'] == reverse and c['map'] == header['id']
                   and c['offset'] == -offset for c in dest['connections']):
            raise ValueError(f"Missing reciprocal connection to {header['id']}")
        x, y = origin
        if direction == 'right':
            valid = x == width - 1 and target == (0, y - offset)
        else:
            valid = y == 0 and target == (x - offset, height - 1)
        if not valid:
            raise ValueError(f"Unexpected connection at {header['id']} {origin}")
        result.append((direction.upper(), 'MAP', dest['id'], *target, surfing))

    if (19, 10) not in grids[0][4] or (19, 9) not in grids[0][3]:
        raise ValueError('Dewford shore no longer supports Surf')
    if centers:
        traverse(0, (2, 11), (19, 10), 0)
    result.append(('UP', 'SURF', grids[0][0]['id'], 19, 9, 1))
    cross(0, 'right', (19, 9), (0, 9), 1)
    traverse(1, (0, 9), (59, 9), 1)
    cross(1, 'right', (59, 9), (0, 9), 1)
    traverse(2, (0, 9), (59, 9), 1)
    cross(2, 'right', (59, 9), (0, 49), 1)
    traverse(3, (0, 49), (16, 24), 1)
    result.append(('UP', 'POS', grids[3][0]['id'], 16, 23, 0))
    traverse(3, (16, 23), (20, 0), 0)
    cross(3, 'up', (20, 0), (20, 59), 0)
    traverse(4, (20, 59), (19, 20), 0)
    if not any(w['dest_map'] == 'MAP_HOENN_SLATEPORT_CITY_POKEMON_CENTER_1F'
               and (w['x'], w['y']) == (19, 19) for w in grids[4][0]['warp_events']):
        raise ValueError('Slateport Center entrance moved')
    if centers:
        result.append(('UP', 'DOOR', 'MAP_HOENN_SLATEPORT_CITY_POKEMON_CENTER_1F', 7, 8, 0))
        result.append(('DOWN', 'DOOR', 'MAP_HOENN_SLATEPORT_CITY', 19, 20, 0))
    return result
