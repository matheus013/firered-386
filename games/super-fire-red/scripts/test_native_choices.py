"""Replay both back paths before accepting every new-game configuration."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops

GAME = Path(__file__).resolve().parents[1]


def exercise(exe, out, case):
    pt, hard, random = case
    keys = [(180, 8), (300, 8), (450, 1), (600, 1)]
    if pt:
        keys.append((680, 16))
    for t in (800, 1040, 1450):
        if hard:
            keys.append((t-50, 128))
        keys.append((t, 1))
    keys.extend([(910, 2), (1140, 1), (1320, 2), (1550, 1), (1740, 1)])
    if random:
        keys.extend([(1240, 128), (1650, 128)])
    # Advance twice, then return to the second controls page.
    keys.extend([(1900, 1), (2050, 1), (2200, 2)])
    tag = f'{pt}{hard}{random}'
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        trace = tmp/'input.txt'
        trace.write_text(''.join(f'{t} {t+3} {key:x}\n' for t,key in sorted(keys)))
        bmp = tmp/'screen.bmp'
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_SAVE_DIR=folder, FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_TEST_INPUT=str(trace), FIRERED_PC_TEST_FRAMES='2350',
                   FIRERED_PC_SCREENSHOT=str(bmp))
        proc = subprocess.run([exe], cwd=tmp, env=env, capture_output=True, timeout=180, check=True)
        log = (proc.stdout+proc.stderr).decode(errors='replace')
        if f'Native state: hardcore={hard} randomizer={random} ' not in log:
            raise ValueError((tag,log[-300:]))
        with Image.open(bmp) as image:
            if image.size != (1280,720) or image.convert('RGB').getcolors(4):
                raise ValueError(tag)
            image.save(out/f'{tag}.png')
        print('PASS mode and randomizer',tag,flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform',choices=['windows','linux'],required=True)
    platform = parser.parse_args().platform
    out = GAME/'output/native-choices'/platform
    out.mkdir(exist_ok=True,parents=True)
    exe = GAME/'output/pc'/platform/('pokemon-g-world.exe' if platform=='windows' else 'pokemon-g-world')
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda c: exercise(exe,out,c), product(range(2),repeat=3)))
    for pt in (0,1):
        with Image.open(out/f'{pt}00.png') as ref:
            for h,r in product(range(2),repeat=2):
                with Image.open(out/f'{pt}{h}{r}.png') as image:
                    diff = ImageChops.difference(ref.convert('RGB'),image.convert('RGB'))
                    diff.paste((0,0,0),(1060,632,1100,664))
                    if diff.getbbox():
                        raise ValueError((pt,h,r,diff.getbbox()))
    if (out/'000.png').read_bytes() == (out/'100.png').read_bytes():
        raise ValueError('Missing translated instructions')


if __name__ == '__main__':
    main()
