"""Exercise Options from the field using isolated copies of English and PT-BR saves."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from test_native_cancel_save import CONTINUE, GAME, run

# Dismiss the journal, then Start, Up twice (Exit -> Options), A.
MENU = CONTINUE + [(t, 2) for t in range(1700, 2800, 40)] + [(2900, 8), (3000, 64), (3050, 64)]
OPEN = MENU + [(3100, 1)]
LANGUAGE = OPEN + [(3300 + 20*i, 128) for i in range(6)]
CASES = {
    'menu': (MENU, 3090),
    'text': (OPEN, 3290),
    'last': (OPEN + [(3300, 64)], 3350),
    'language': (LANGUAGE, 3450),
    'speed': (LANGUAGE + [(3460, 128)], 3500),
    'back': (LANGUAGE + [(3460, 128), (3510, 2)], 3680),
}


def verify_focus(folder):
    # Default SDL viewport centers a 240x160 screen at 4x. The arrow has
    # four columns of heights 7, 5, 3 and 1 px, a total of 256 output pixels.
    for name, row in [('text', 0), ('last', 8), ('language', 6), ('speed', 7)]:
        with Image.open(folder / (name+'.png')) as shot:
            if shot.size != (1280, 720):
                raise ValueError(f'Unexpected viewport {shot.size}')
            strip = shot.convert('RGB').crop((224, 264, 252, 628))
        arrow = {(x, y) for x in range(strip.width) for y in range(strip.height)
                 if strip.getpixel((x, y))[2] - strip.getpixel((x, y))[0] > 110}
        expected = {(8 + 4*i + dx, 16 + 40*row + 4*i + dy)
                    for i in range(4) for dx in range(4) for dy in range(4*(7-2*i))}
        if arrow != expected:
            raise ValueError(f'Wrong or duplicate cursor in {folder.name}/{name}')
    # Ignore animated overworld sprites. B must restore both the Start menu
    # (including its cursor) and the option description at the bottom.
    with Image.open(folder/'menu.png') as menu, Image.open(folder/'back.png') as back:
        diff = ImageChops.difference(menu.convert('RGB'), back.convert('RGB'))
        if diff.crop((852, 58, 1100, 500)).getbbox() or diff.crop((160, 528, 1120, 670)).getbbox():
            raise ValueError(f'B did not return to Options in Start menu ({folder.name})')
    print('PASS Options focus', folder.name)


def record(exe, folder, source, name):
    original = source.read_bytes()
    if len(original) != 131072:
        raise ValueError('Expected 128 KiB save')
    with TemporaryDirectory(prefix='gworld-options-') as tmp:
        save = Path(tmp) / 'firered-386.sav'
        save.write_bytes(original)
        state = run(exe, folder, Path(tmp), *CASES[name], name)
        if save.read_bytes() != original or source.read_bytes() != original:
            raise ValueError(f'Unexpected save change during {name}')
        print('PASS capture', folder.name, name, state, flush=True)
        return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    exe = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
    out = GAME / 'output/native-options' / args.platform
    digest = sha256(exe.read_bytes()).hexdigest()
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {}
        for lang in ('en', 'ptbr'):
            folder = out / lang
            folder.mkdir(parents=True, exist_ok=True)
            jobs[lang] = [pool.submit(record, exe, folder, getattr(args, lang), n) for n in CASES]
        for lang, group in jobs.items():
            if len({tuple(job.result()) for job in group}) != 1:
                raise ValueError(f'Inconsistent map or party in {lang}')
            verify_focus(out / lang)
    with Image.open(out/'en/text.png') as en, Image.open(out/'ptbr/text.png') as pt:
        if not ImageChops.difference(en.convert('RGB'), pt.convert('RGB')).crop((245, 135, 530, 205)).getbbox():
            raise ValueError('Options header identical in both languages')
    if sha256(exe.read_bytes()).hexdigest() != digest:
        raise ValueError('Executable changed during run')
    (out / 'results.json').write_text(json.dumps({'sha256': digest, 'cases': list(CASES)}, indent=2))


if __name__ == '__main__':
    main()
