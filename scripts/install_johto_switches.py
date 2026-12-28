"""Apply sequential switches to the installed Violet and Cianwood gyms."""
import argparse
import json
from pathlib import Path

# Each switch reveals the next. Gate cells keep their original elevations.
# (plate x, plate y, rows of tiles revealed from the near side to the far side)
VIOLET = (
    (6, 13, [[(11, y), (12, y)] for y in (12, 11)]),
    (12, 9, [[(8, y), (9, y), (10, y)] for y in (8, 7)]),
)
CIANWOOD = (
    (4, 8, [[(10, 7), (17, 7)]]),
    (14, 6, [[(10, 5)]]),
    (5, 4, [[(10, 3)]]),
)


def install_room(game, city, stages, plate, floor, closed, opened):
    name = f'Johto_{city}City_Gym'
    folder = game/'data/maps'/name
    header = folder/'map.json'
    area = json.loads(header.read_bytes())
    prefix = name + '_Switch'
    load = prefix + 'Load'
    events = []
    lines = [name+'_MapScripts::', '\tmap_script MAP_SCRIPT_ON_LOAD, '+load,
             '\t.byte 0', '', load+'::']

    def tile(x, y, block, blocked=0):
        return f'\tsetmetatile {x}, {y}, {block:#x}, {blocked}'

    # A loaded save must restore its board even when the player is on a lift.
    for _, _, rows in stages:
        for row in rows:
            lines.extend(tile(x, y, closed, 1) for x, y in row)
    def mat(x, y, active):
        if city == 'Cianwood':
            return [tile(x, y, plate if active else floor),
                    tile(x+1, y, plate+2 if active else floor)]
        return [tile(x, y, plate if active else floor)]

    lines.extend(mat(*stages[0][:2], True))
    for i in range(1, len(stages)+1):
        lines.append(f'\tcall_if_ge VAR_TEMP_1, {i}, {prefix}Restore{i}')
    lines += ['\tend', '']

    for i, (x, y, rows) in enumerate(stages, 1):
        label = prefix + str(i)
        events.append(dict(type='trigger', x=x, y=y, elevation=0, var='VAR_TEMP_1',
                           var_value=str(i-1), script=label))
        if city == 'Cianwood':
            events.append(dict(events[-1], x=x+1))
        lines += [label+'::', '\tlockall', '\tplayse SE_SWITCH', '\tdelay 8',
                  '\tplayse SE_SLIDING_DOOR']
        parts = [label+f'Row{j}' for j in range(len(rows))]
        for part in parts:
            lines += ['\tcall '+part, '\tspecial DrawWholeMapView', '\tdelay 8']
        lines += [f'\tsetvar VAR_TEMP_1, {i}', '\treleaseall', '\tend', '',
                  prefix+f'Restore{i}::']
        lines += ['\tcall '+part for part in parts] + ['\treturn', '']
        for j, (part, row) in enumerate(zip(parts, rows)):
            lines.append(part+'::')
            lines.extend(tile(u, v, opened) for u, v in row)
            if j == len(rows)-1:
                lines.extend(mat(x, y, False))
                if i < len(stages):
                    lines.extend(mat(*stages[i][:2], True))
            lines += ['\treturn', '']

    area['coord_events'] = events
    header.write_bytes((json.dumps(area,indent=2,ensure_ascii=False)+'\n').encode())
    (folder/'scripts.inc').write_bytes(('\n'.join(lines).rstrip()+'\n').encode())


def install(game):
    install_room(game, 'Violet', VIOLET, 0x339, 0x2e6, 0x2eb, 0x2e6)
    install_room(game, 'Cianwood', CIANWOOD, 0x308, 0x2ea, 0x2dd, 0x2df)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    install(parser.parse_args().game)
