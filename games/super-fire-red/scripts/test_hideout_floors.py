"""Check both hideouts from the entrance floors with an instrumented mGBA build."""
import argparse
import json
import struct
from pathlib import Path
from test_victory_road import run_paths
import test_dewford_journey as driver

M = 'MAP_HOENN_MAGMA_HIDEOUT_'
A = 'MAP_HOENN_AQUA_HIDEOUT_'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('bases-pre' if args.baseline else 'bases-post')
    out.mkdir(exist_ok=True)
    paths = [[(M+'1F', 31, 4)], [(A+'1F', 22, 2)]]
    if not args.baseline:
        paths = []
        data = driver.GAME/'data'
        maps = {m['id']: m for p in sorted((data/'maps').glob('Hoenn_*Hideout_*/map.json'))
                for m in [json.loads(p.read_bytes())]}
        layouts = {l['id']: l for l in json.loads((data/'layouts/layouts.json').read_bytes())['layouts'] if 'id' in l}
        for name, area in maps.items():
            layout = layouts[area['layout']]
            raw = (driver.GAME/layout['blockdata_filepath']).read_bytes()
            for warp in area['warp_events']:
                if warp['dest_map'] not in maps:
                    continue
                room, x, y = warp['dest_map'], warp['x'], warp['y']
                dest = maps[room]['warp_events'][int(warp['dest_warp_id'])]
                target = room, dest['x'], dest['y']
                below = struct.unpack_from('<H', raw, 2*((y+1)*layout['width']+x))[0]
                if name.startswith(M) and below & 0xc00:
                    paths.append([(name,x,y),('DOWN', *target)])
                elif below & 0xc00:
                    paths.append([(name,x,y-1),('DOWN', *target)])
                else:
                    paths.append([(name,x,y+1),('UP', *target)])
        assert len(paths) == 54, len(paths)
    run_paths(build, out, paths)


if __name__ == '__main__':
    main()
