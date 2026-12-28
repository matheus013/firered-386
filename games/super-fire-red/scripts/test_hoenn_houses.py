"""Check both doormat exits in the new Hoenn interior group on disposable mGBA builds."""
import argparse
import json
from pathlib import Path

import test_dewford_journey as driver
from test_victory_road import run_paths


def paths(baseline):
    maps = driver.GAME / 'data/maps'
    names = json.loads((maps / 'map_groups.json').read_text())['gMapGroup_HoennInteriors']
    layouts = json.loads((maps.parent/'layouts/layouts.json').read_text())['layouts']
    generic = {l['id'] for l in layouts if l.get('secondary_tileset') == 'gTileset_HoennPilotHouse'}
    count = 0
    for name in names:
        house = json.loads((maps / name / 'map.json').read_text())
        if house['layout'] not in generic:
            continue
        town = json.loads((maps / name.rsplit('_', 1)[0] / 'map.json').read_text())
        door, = [w for w in town['warp_events'] if w['dest_map'] == house['id']]
        start = (town['id'], door['x'], door['y'] + 1)
        entry, other = house['warp_events']
        x, y = entry['x'], entry['y']
        inside = ('UP', house['id'], x, y)
        side = 'LEFT' if other['x'] < x else 'RIGHT'
        yield [start] if baseline else [start, inside, ('DOWN', *start)]
        if not baseline:
            yield [start, inside, (side, house['id'], other['x'], other['y']), ('DOWN', *start)]
        count += 1
    if count != 52:
        raise ValueError('Incomplete house coverage')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'houses'
    out.mkdir(exist_ok=True)
    run_paths(build, out, list(paths(args.baseline)), baseline=args.baseline)


if __name__ == '__main__':
    main()
