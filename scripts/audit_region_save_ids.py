"""Compare map group, layout, door and NPC positions with an earlier Git revision."""
from argparse import ArgumentParser
import json
from pathlib import Path
from subprocess import check_output

ROOT = Path(__file__).resolve().parents[1]
DATA = Path('games/super-fire-red/data')


def git(*args):
    return check_output(['git', *args], cwd=ROOT)


def compare(base, relative):
    path = DATA/relative
    return json.loads(git('show', f'{base}:{path.as_posix()}')), json.loads((ROOT/path).read_bytes())


def check_prefix(original, current, label):
    if current[:len(original)] != original:
        raise ValueError(f'{label}: existing slot removed, replaced or reordered')


def audit(base):
    ref = git('rev-parse','--verify','--end-of-options',base+'^{commit}').decode().strip()
    old, new = compare(ref, 'maps/map_groups.json')
    for group in ['group_order', *old['group_order']]:
        check_prefix(old[group], new[group], group)
    before, after = compare(ref,'layouts/layouts.json')
    layouts = before['layouts']
    check_prefix(layouts, after['layouts'], 'layout definitions')

    # Read only pre-existing map headers that changed. A removed file is a failure.
    paths = git('diff','--no-renames','--name-only','--diff-filter=MD','-z',ref,'--',
                (DATA/'maps').as_posix()).decode().split('\0')
    changed = []
    for path in filter(None, paths):
        if not path.endswith('/map.json'):
            continue
        a, b = compare(ref, Path(path).relative_to(DATA))
        if a['id'] != b['id']:
            raise ValueError(f'{path}: map ID changed')
        check_prefix(a['warp_events'], b['warp_events'], path)
        def positions(header):
            return [(row['x'],row['y']) for row in header['object_events']]
        check_prefix(positions(a), positions(b), path)
        if a['layout'] != b['layout']:
            changed.append((a['name'], a['layout'], b['layout']))
    return {'base':ref, 'groups':len(old['group_order']), 'layout_slots':len(layouts),
            'maps_needing_reload_tests':changed}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('base', help='Earlier commit or tag to compare against the current worktree')
    print(json.dumps(audit(parser.parse_args().base),indent=2))
