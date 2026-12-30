"""Replay field Bag navigation through Windows MapXInputButtons, without hardware."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
from test_native_cancel_save import GAME, run
from test_native_field_bag import CASES

# Xbox A/B, Back/Start, D-pad right/left/up/down and right/left shoulders.
BUTTONS = (0x1000, 0x2000, 0x20, 0x10, 8, 4, 1, 2, 0x200, 0x100)


def simulate(exe, source, lang, output):
    folder = output/lang
    folder.mkdir(exist_ok=True, parents=True)
    original = source.read_bytes()
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        save = tmp/'firered-386.sav'
        save.write_bytes(original)
        result = {}
        for name, (keys, frames) in CASES.items():
            trace = [(t, sum(code for i, code in enumerate(BUTTONS) if mask & (1 << i)))
                     for t, mask in keys]
            result[name] = run(exe, folder, tmp, trace, frames, name, xinput=True)
            if save.read_bytes() != original or source.read_bytes() != original:
                raise ValueError('Save modified')
            print('XInput', lang, name, flush=True)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    exe = GAME/'output/pc/windows/pokemon-g-world.exe'
    base = GAME/'output/native-field-bag/windows'
    out = GAME/'output/native-pad-bag/windows'
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {lang: pool.submit(simulate, exe, getattr(args, lang), lang, out)
                for lang in ('en', 'ptbr')}
        states = {lang: job.result() for lang, job in jobs.items()}
    reference = json.loads((base/'results.json').read_text())
    if reference['sha256'] != sha256(exe.read_bytes()).hexdigest() or reference['cases'] != states:
        raise ValueError('Build or game state differs from field Bag test')
    for lang in states:
        for name in CASES:
            path = Path(lang)/(name+'.png')
            with Image.open(out/path) as test, Image.open(base/path) as plain:
                if test.size != plain.size or ImageChops.difference(test, plain).getbbox():
                    raise ValueError(path)
    print('PASS programmed XInput matches GBA buttons')


if __name__ == '__main__':
    main()
