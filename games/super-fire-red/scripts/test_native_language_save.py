"""Switch language via Options, save from the field and restart the desktop game."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from test_native_cancel_save import GAME, run
from test_native_options import LANGUAGE

CHANGE = LANGUAGE + [(3460, 0x10)]  # Right toggles EN/PT-BR.
# B applies the settings and restores the Start cursor on Options.
# Up to Save, A to open, then confirm and finish the save dialog.
SAVE = CHANGE + [(3510, 2), (3730, 0x40), (3800, 1), (4100, 1), (4400, 1), (4700, 1)]


def exercise(exe, folder, source):
    folder.mkdir(parents=True, exist_ok=True)
    original = source.read_bytes()
    if len(original) != 131072:
        raise ValueError('Expected a 128 KiB save')
    with TemporaryDirectory(prefix='gworld-language-') as directory:
        tmp = Path(directory)
        save = tmp / 'firered-386.sav'
        save.write_bytes(original)
        before = run(exe, folder, tmp, LANGUAGE, 3450, 'before')
        changed = run(exe, folder, tmp, CHANGE, 3500, 'changed')
        if before != changed or save.read_bytes() != original:
            raise ValueError('Options modified the save before explicit confirmation')
        written = run(exe, folder, tmp, SAVE, 5200, 'saved')
        saved = save.read_bytes()
        if written[:-1] != before[:-1] or written[-1] != before[-1]+1 or saved == original:
            raise ValueError(f'Expected one save without changing team or location: {before} -> {written}')
        loaded = run(exe, folder, tmp, LANGUAGE, 3450, 'reloaded')
        if loaded != written or save.read_bytes() != saved or source.read_bytes() != original:
            raise ValueError('Reload mismatch or source save changed')
    print('PASS save/reload', folder.name, before, loaded, flush=True)
    return {'before': before, 'after': loaded}


def verify(folder, opposite):
    with Image.open(folder/'before.png') as before, Image.open(folder/'changed.png') as changed, \
         Image.open(folder/'reloaded.png') as loaded, Image.open(opposite/'before.png') as reference:
        # Compare the translated header with the other profile. Its text speed,
        # frame and battle preferences may legitimately differ from this save.
        header = (245, 135, 530, 205)
        if before.crop(header).tobytes() == reference.crop(header).tobytes():
            raise ValueError('Initial languages did not differ')
        if changed.crop(header).tobytes() != reference.crop(header).tobytes():
            raise ValueError('Options failed to redraw in the target language')
        if ImageChops.difference(changed.convert('RGB'), loaded.convert('RGB')).getbbox():
            raise ValueError('Options changed between language switch and reload')
    print('PASS language', folder.name, '->', opposite.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux','windows'], required=True)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    exe = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
    out = GAME / 'output/native-language-save' / args.platform
    digest = sha256(exe.read_bytes()).hexdigest()
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {lang: pool.submit(exercise, exe, out/lang, getattr(args, lang))
                for lang in ('en','ptbr')}
        cases = {lang: job.result() for lang, job in jobs.items()}
    verify(out/'en', out/'ptbr')
    verify(out/'ptbr', out/'en')
    if sha256(exe.read_bytes()).hexdigest() != digest:
        raise ValueError('Executable changed during run')
    (out/'results.json').write_text(json.dumps({'sha256': digest, 'cases': cases}, indent=2))


if __name__ == '__main__':
    main()
