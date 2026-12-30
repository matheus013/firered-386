"""Browse every field Bag pocket and exit with B on isolated desktop saves."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from test_native_cancel_save import CONTINUE, GAME, run

# Use profiles with a Pokédex. Start -> Down twice -> Bag.
MENU = CONTINUE + [(t, 2) for t in range(1700, 2800, 40)] + [(2900, 8), (3000, 128), (3050, 128)]
ITEMS = MENU + [(3100, 1)]
KEY_ITEMS = ITEMS + [(3330, 16)]
BALLS = KEY_ITEMS + [(3430, 16)]
CASES = {
    'menu': (MENU, 3090),
    'items': (ITEMS, 3300),
    'key-items': (KEY_ITEMS, 3400),
    'balls': (BALLS, 3500),
    'back': (BALLS + [(3530, 32), (3630, 32), (3730, 2)], 3950),
}
HEADER = (179, 60, 475, 147)


def count_color(image, box, target):
    area = image.crop(box)
    return sum(n for n, rgb in area.getcolors(area.width * area.height) if rgb == target)


def verify(folder):
    titles = set()
    for name, expected in [('items', (False, True)), ('key-items', (True, True)), ('balls', (True, False))]:
        with Image.open(folder / (name+'.png')) as shot:
            if shot.size != (1280, 720):
                raise ValueError(f'Unexpected native viewport {shot.size}')
            image = shot.convert('RGB')
        # SDL shows the 240x160 viewport centered at 4x. Pocket arrows have
        # orange fill, and should be absent on the closed side at either end.
        arrows = tuple(count_color(image, box, (255, 82, 0)) > 200 for box in
                       [(166, 280, 223, 375), (425, 280, 485, 375)])
        if arrows != expected:
            raise ValueError(f'{name}: wrong pocket or missing arrows {arrows}')
        if count_color(image, HEADER, (98, 98, 98)) < 800:
            raise ValueError(f'{name}: missing pocket title')
        if count_color(image, (530, 70, 1088, 422), (255, 255, 205)) < 90000:
            raise ValueError(f'{name}: no inventory panel')
        if count_color(image, (318, 503, 1112, 670), (255, 255, 255)) < 500:
            raise ValueError(f'{name}: missing description')
        titles.add(image.crop(HEADER).tobytes())
    if len(titles) != 3:
        raise ValueError('Expected three different pocket titles')
    with Image.open(folder/'menu.png') as menu, Image.open(folder/'back.png') as back:
        # Ignore overworld background and moving NPCs.
        diff = ImageChops.difference(menu.convert('RGB'), back.convert('RGB'))
        if diff.crop((852, 58, 1100, 500)).getbbox() or diff.crop((160, 528, 1120, 670)).getbbox():
            raise ValueError('B did not restore the Bag entry and description')
    print('PASS field Bag', folder.name, flush=True)


def exercise(exe, folder, source):
    folder.mkdir(parents=True, exist_ok=True)
    original = source.read_bytes()
    if len(original) != 131072:
        raise ValueError('Expected a 128 KiB save')
    with TemporaryDirectory(prefix='gworld-bag-') as directory:
        tmp = Path(directory)
        save = tmp / 'firered-386.sav'
        save.write_bytes(original)
        states = {}
        for name, (keys, frames) in CASES.items():
            states[name] = run(exe, folder, tmp, keys, frames, name)
            if save.read_bytes() != original or source.read_bytes() != original:
                raise ValueError(f'Save modified during {name}')
            print('PASS capture', folder.name, name, flush=True)
        if len({tuple(s) for s in states.values()}) != 1:
            raise ValueError('Map, team or save counter changed during Bag navigation')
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
    out = GAME / 'output/native-field-bag' / args.platform
    digest = sha256(exe.read_bytes()).hexdigest()
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {lang: pool.submit(exercise, exe, out/lang, getattr(args, lang)) for lang in ('en', 'ptbr')}
        result = {lang: job.result() for lang, job in jobs.items()}
    for name in ('items', 'key-items', 'balls'):
        with Image.open(out/'en'/(name+'.png')) as en, Image.open(out/'ptbr'/(name+'.png')) as pt:
            same_header = en.crop(HEADER).tobytes() == pt.crop(HEADER).tobytes()
            # POKé BALLS is shared with the original item name.
            if same_header != (name == 'balls'):
                raise ValueError(f'Unexpected EN/PT-BR pocket title for {name}')
            if name in ('balls', 'key-items'):
                label = (545, 80, 850, 140)
                if en.crop(label).tobytes() != pt.crop(label).tobytes():
                    raise ValueError(f'Item label differs in {name}')
                description = (330, 510, 1100, 660)
                if en.crop(description).tobytes() == pt.crop(description).tobytes():
                    raise ValueError(f'Missing translated description for {name}')
    if sha256(exe.read_bytes()).hexdigest() != digest:
        raise ValueError('Executable changed during run')
    (out/'results.json').write_text(json.dumps({'sha256': digest, 'cases': result}, indent=2))


if __name__ == '__main__':
    main()
