"""Test failed disk writes and single-bank corruption on disposable native saves."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from test_native_cancel_save import GAME, TITLE, run
from test_native_language_save import SAVE, LANGUAGE


def exercise(exe, out, profile):
    out.mkdir(exist_ok=True, parents=True)
    original = profile.read_bytes()
    if len(original) != 131072:
        raise ValueError("Expected 128 KiB profile")
    with TemporaryDirectory(prefix="gworld-recovery-") as temp:
        tmp = Path(temp)
        save = tmp / 'firered-386.sav'
        save.write_bytes(original)
        before = run(exe, out, tmp, LANGUAGE, 3450, 'before')
        # Opening a directory for writing fails even with administrator privileges.
        obstacle = tmp / 'firered-386.sav.tmp'
        obstacle.mkdir()
        # SAVE switches language first. Keep the failure dialog in the profile language.
        failed = run(exe, out, tmp, [k for k in SAVE if k != (3460, 0x10)], 5200, 'write-error')
        if 'Unable to create pending save' not in (out/'write-error.log').read_text('utf8'):
            raise ValueError("No storage failure observed")
        if failed != before or save.read_bytes() != original:
            raise ValueError(("Rollback failed", before, failed))
        obstacle.rmdir()
        if run(exe, out, tmp, LANGUAGE, 3450, 'reloaded') != before:
            raise ValueError("Reload after failed write changed game state")
        after = run(exe, out, tmp, SAVE, 5200, 'retry')
        if after[:-1] != before[:-1] or after[-1] != before[-1] + 1:
            raise ValueError(("Retry failed", before, after))
        valid = save.read_bytes()
        if run(exe, out, tmp, LANGUAGE, 3450, 'saved') != after:
            raise ValueError("Could not read new save")
        damaged = bytearray(valid)
        # Toggle one checksum bit in the latest bank. Leave the earlier bank valid.
        offset = (after[-1] % 2) * 14 * 4096
        if int.from_bytes(valid[offset+4092:offset+4096], "little") != after[-1]:
            raise ValueError("Unexpected sector layout")
        damaged[offset+0xff6] ^= 1
        save.write_bytes(damaged)
        keys = TITLE + [(450, 1)]
        for label, frames in [('corruption', 850), ('previous', 1150), ('continue', 1500)]:
            recovered = run(exe, out, tmp, keys, frames, label)
            if recovered != before or save.read_bytes() != damaged:
                raise ValueError(("No previous save recovered", recovered, before))
            with Image.open(out/(label+'.png')) as shot:
                # Two warning pages in the lower panel, then Continue at the top.
                panel = (300, 520, 980, 645) if label != 'continue' else (280, 80, 1030, 355)
                pixels = shot.crop(panel).convert('L').histogram()
                if sum(pixels[245:]) < 40000 or sum(pixels[:165]) < 900:
                    raise ValueError(("Missing dialog", label))
            keys = keys + [(frames+50, 1)]
        for first, second in [('before','reloaded'), ('corruption','previous'), ('before','saved')]:
            match = (out/(first+'.png')).read_bytes() == (out/(second+'.png')).read_bytes()
            if match != (first == 'before' and second == 'reloaded'):
                raise ValueError(("Unexpected frame comparison", first, second))
        if profile.read_bytes() != original:
            raise ValueError("Source changed")
    print("PASS", out.name, before, after, recovered, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['windows','linux'], required=True)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    exe = GAME/'output/pc'/args.platform/('pokemon-g-world.exe' if args.platform == 'windows' else 'pokemon-g-world')
    out = GAME/'output/native-recovery'/args.platform
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(exercise, exe, out/lang, getattr(args, lang)) for lang in ('en','ptbr')]
        for job in jobs:
            job.result()


if __name__ == '__main__':
    main()
