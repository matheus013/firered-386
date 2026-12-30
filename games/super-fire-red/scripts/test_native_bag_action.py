"""Exercise the Exp. Share action menu in two isolated desktop profiles.

Each input sequence starts from a save with Exp. Share first in Key Items,
unlocked and enabled. Neither the original nor its test copy may change.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from test_native_field_bag import GAME, KEY_ITEMS, count_color, run

ACTION = KEY_ITEMS + [(3480, 1)]
# Hold the confirmation for 210 emulated frames (about 3.5 seconds).
# Dismiss OFF with B and ON with A. The second use must be deliberate.
OFF = ACTION + [(3540, 1)]
ON = OFF + [(3780, 2), (3880, 1), (3940, 1)]
CASES = {
    'action': (ACTION, 3520),
    'cancelled': (ACTION + [(3540, 2)], 3650),
    'off': (OFF, 3750),
    'on': (ON, 4150),
    'back': (ON + [(4200, 1)], 4300),
}


def verify(folder):
    def load(name):
        with Image.open(folder / (name+'.png')) as shot:
            if shot.size != (1280, 720):
                raise ValueError(f'Unexpected viewport {shot.size}')
            return shot.convert('RGB')

    action = load('action')
    ink = (98, 98, 98)
    white = (255, 255, 255)
    if count_color(action, (865, 465, 890, 515), ink) < 300:
        raise ValueError('Missing Use cursor')
    for y in (468, 532, 596):
        if count_color(action, (892, y, 1100, y+46), ink) < 350:
            raise ValueError(f'Missing action at row {y}')
    cancelled, back = load('cancelled'), load('back')
    if count_color(cancelled, (318, 503, 1112, 670), (0, 123, 197)) < 50000:
        raise ValueError('B did not restore the item description')
    # Exclude moving arrows and the animated bag from the comparison.
    diff = ImageChops.difference(cancelled, back)
    if diff.crop((530, 72, 1088, 440)).getbbox() or diff.crop((318, 510, 1100, 665)).getbbox():
        raise ValueError('The list or description changed after toggling twice')
    off, on = load('off'), load('on')
    for y in (530, 586):
        box = (212, y, 1015, y+50)
        for message in (off, on):
            if count_color(message, box, white) < 18000 or count_color(message, box, ink) < 1200:
                raise ValueError(f'Confirmation missing or dismissed too early at row {y}')
        if not ImageChops.difference(off.crop(box), on.crop(box)).getbbox():
            raise ValueError('The second use did not change the confirmation')
    print('PASS action, cancellation, OFF and ON', folder.name, flush=True)


def exercise(exe, folder, source):
    folder.mkdir(parents=True, exist_ok=True)
    original = source.read_bytes()
    if len(original) != 131072:
        raise ValueError('Expected a 128 KiB save')
    with TemporaryDirectory(prefix='gworld-exp-share-') as directory:
        tmp = Path(directory)
        save = tmp / 'firered-386.sav'
        save.write_bytes(original)
        states = {}
        for name, (keys, frames) in CASES.items():
            states[name] = run(exe, folder, tmp, keys, frames, name)
            if save.read_bytes() != original or source.read_bytes() != original:
                raise ValueError(f'Save changed during {name}')
            print('PASS capture', folder.name, name, flush=True)
        if len({tuple(s) for s in states.values()}) != 1:
            raise ValueError('Map, party or save counter changed')
    verify(folder)
    return states


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    exe = GAME / 'output/pc' / args.platform / ('pokemon-g-world'+suffix)
    digest = sha256(exe.read_bytes()).hexdigest()
    out = GAME / 'output/native-bag-action' / args.platform
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {lang: pool.submit(exercise, exe, out/lang, getattr(args, lang)) for lang in ('en','ptbr')}
        result = {lang: job.result() for lang, job in jobs.items()}
    for name in ('action', 'off', 'on'):
        with Image.open(out/'en'/(name+'.png')) as en, Image.open(out/'ptbr'/(name+'.png')) as pt:
            if en.crop((212, 530, 1080, 640)).tobytes() == pt.crop((212, 530, 1080, 640)).tobytes():
                raise ValueError(f'Identical EN and PT text in {name}')
    if sha256(exe.read_bytes()).hexdigest() != digest:
        raise ValueError('Executable changed during run')
    (out/'results.json').write_text(json.dumps({'sha256': digest, 'cases': result}, indent=2))


if __name__ == '__main__':
    main()
