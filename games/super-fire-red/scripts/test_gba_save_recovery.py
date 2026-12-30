"""Recover the earlier flash bank after checksum corruption under mGBA."""
import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image

HERE = Path(__file__).resolve().parent


def exercise(exe, tmp, profile, out):
    out.mkdir(parents=True, exist_ok=True)
    original = profile.read_bytes()
    if len(original) != 131072:
        raise ValueError("Expected 128 KiB save")
    counters = [int.from_bytes(original[start+4092:start+4096], 'little') for start in (0,14*4096)]
    if abs(counters[0]-counters[1]) != 1:
        raise ValueError("Expected two consecutive saves")
    damaged = bytearray(original)
    damaged[counters.index(max(counters))*14*4096 + 0xff6] ^= 1
    trace = '0 180\n8 3\n0 117\n8 3\n0 147\n1 3\n0 397\n'
    trace += '0 50\n1 3\n0 247\n'
    for label in ('corruption','previous','continue'):
        (tmp/'resume.sav').write_bytes(damaged)
        subprocess.run([exe, HERE.parent/'output/pokemon-g-world-dev.gba', tmp, 'continue'],
                       input=trace, text=True, check=True, capture_output=True, timeout=90)
        with Image.open(tmp/'screen.png') as shot:
            panel = (16, 120, 220, 150) if label != 'continue' else (30, 8, 210, 85)
            hist = shot.crop(panel).convert('L').histogram()
            if sum(hist[245:]) < 4200 or sum(hist[:165]) < 100:
                raise RuntimeError((label, 'Missing prompt or menu', sum(hist[245:]), sum(hist[:165])))
        shutil.copyfile(tmp/'screen.png', out/(label+'.png'))
        trace += '0 50\n1 3\n0 247\n'
    if profile.read_bytes() != original:
        raise ValueError("Source modified")
    if (out/'corruption.png').read_bytes() == (out/'previous.png').read_bytes():
        raise RuntimeError('Did not advance the warning')
    print('PASS', out.name, counters)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        tmp = Path(work)
        exe = tmp/'route'
        subprocess.run(['gcc','-O2',HERE/'route_player.c','-o',exe,'-lmgba','-lpng'],check=True)
        for lang in ('en','ptbr'):
            exercise(exe, tmp, getattr(args,lang), HERE.parent/'output/native-recovery/gba'/lang)


if __name__ == '__main__':
    main()
