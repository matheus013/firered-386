"""Choose unobstructed coastal test cells from installed map geometry."""
import json
import struct


def coastal_grid(game, layouts, tilesets, name):
    header = json.loads((game / 'data/maps' / name / 'map.json').read_text())
    layout = layouts[header['layout']]
    blocks = [v for (v,) in struct.iter_unpack('<H', (game / layout['blockdata_filepath']).read_bytes())]
    w, h = layout['width'], layout['height']
    occupied = {(o['x'], o['y']) for o in header.get('object_events', [])}
    water, land = set(), set()
    for i, v in enumerate(blocks):
        pos = (i % w, i // w)
        if v >> 10 & 3 or pos in occupied:
            continue
        tile = v & 1023
        behavior = (tilesets[layout['primary_tileset']][tile] if tile < 640
                    else tilesets[layout['secondary_tileset']][tile - 640]) & 511
        if behavior in (0x10, 0x12, 0x15):
            water.add(pos)
        elif behavior in (0, 0x17, 0x21):
            land.add(pos)
    return header, w, h, water, land


def component(cells, starts):
    reached = cells.intersection(starts)
    pending = list(reached)
    while pending:
        for cell in adjacent(pending.pop()):
            if cell in cells and cell not in reached:
                reached.add(cell)
                pending.append(cell)
    return reached


def check_dewford_corridor(game, layouts, tilesets):
    """Require one connected water path, even when individual edges still work."""
    names = ['DewfordTown', 'Route107', 'Route108', 'Route109']
    grids = [coastal_grid(game, layouts, tilesets, 'Hoenn_' + name) for name in names]
    reachable = set()
    for index, (header, width, height, water, land) in enumerate(grids):
        if index == 0:
            land = component(land, {(2, 11)})  # Outside Dewford Pokemon Center
            reachable = {cell for cell in water if any(n in land for n in adjacent(cell))}
        else:
            previous, prev_width = grids[index - 1][:2]
            offset = next(c['offset'] for c in previous['connections']
                          if c['map'] == header['id'] and c['direction'] == 'right')
            if not any(c['map'] == previous['id'] and c['direction'] == 'left'
                       and c['offset'] == -offset for c in header['connections']):
                raise ValueError(f"Missing return connection at {names[index]}")
            reachable = {(0, y - offset) for x, y in reachable if x == prev_width - 1} & water
        if not reachable:
            raise ValueError(f"No continuous Surf path to {names[index]}")
        reachable = component(water, reachable)
    city, _, city_height, _, city_land = coastal_grid(game, layouts, tilesets, 'Hoenn_SlateportCity')
    offset = next(c['offset'] for c in header['connections']
                  if c['map'] == city['id'] and c['direction'] == 'up')
    if not any(c['map'] == header['id'] and c['direction'] == 'down'
               and c['offset'] == -offset for c in city['connections']):
        raise ValueError('Missing return connection from Slateport')
    city_land = component(city_land, {(19, 20)})  # Outside Slateport Pokemon Center
    land = component(land, {(x + offset, 0) for x, y in city_land if y == city_height - 1})
    if not any(n in land for cell in reachable for n in adjacent(cell)):
        raise ValueError('No reachable landing on Route 109')


def adjacent(cell):
    x, y = cell
    return ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))


def water_cases(game, layouts, tilesets):
    check_dewford_corridor(game, layouts, tilesets)

    def grid(name):
        return coastal_grid(game, layouts, tilesets, name)

    result = []
    name = 'Hoenn_DewfordTown'
    header, w, h, water, land = grid(name)
    for x, y in sorted(land):
        for dx, dy, key, back in ((1, 0, 'RIGHT', 'LEFT'), (-1, 0, 'LEFT', 'RIGHT'),
                                  (0, 1, 'DOWN', 'UP'), (0, -1, 'UP', 'DOWN')):
            if (x + dx, y + dy) in water:
                result.append((header['id'], x, y, [(key, 'SURF'), (back, 'POS')],
                               [(header['id'], {(x + dx, y + dy)}), (header['id'], {(x, y)})], [1, 0]))
                break
        if result:
            break
    if not result:
        raise ValueError('No unobstructed Dewford shore found')

    for source, dest in (('Route104', 'Route105'), ('Route105', 'Route106'),
                         ('Route106', 'DewfordTown'), ('DewfordTown', 'Route107'),
                         ('Route107', 'Route108'), ('Route108', 'Route109'),
                         ('Route121', 'Route122'), ('Route122', 'Route123')):
        a, w, h, water, _ = grid('Hoenn_' + source)
        b, bw, bh, target, _ = grid('Hoenn_' + dest)
        connection = next(c for c in a['connections'] if c['map'] == b['id'])
        direction, offset = connection['direction'], connection['offset']
        found = False
        for x, y in sorted(water):
            if direction == 'down' and y == h - 1:
                cell, key, back = (x - offset, 0), 'DOWN', 'UP'
            elif direction == 'up' and y == 0:
                cell, key, back = (x - offset, bh - 1), 'UP', 'DOWN'
            elif direction == 'right' and x == w - 1:
                cell, key, back = (0, y - offset), 'RIGHT', 'LEFT'
            elif direction == 'left' and x == 0:
                cell, key, back = (bw - 1, y - offset), 'LEFT', 'RIGHT'
            else:
                continue
            if cell in target:
                result.append((a['id'], x, y, [(key, 'MAP'), (back, 'MAP')],
                               [(b['id'], {cell}), (a['id'], {(x, y)})], [1, 1]))
                found = True
                break
        if not found:
            raise ValueError(f'No unobstructed water connection: {source} -> {dest}')
    return result
