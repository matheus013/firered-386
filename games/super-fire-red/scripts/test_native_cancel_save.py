"""Cancel save deletion at the title screen on isolated copies of EN and PT-BR saves."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image

GAME = Path(__file__).resolve().parents[1]
TITLE = [(180, 8), (300, 8)]
PROMPT = TITLE + [(450, 0x46)]  # Up + Select + B
CONTINUE = TITLE + [(450, 1), (800, 1), (1100, 2), (1300, 1), (1600, 2)]
STATE = re.compile(r'Native state: hardcore=(\d+) randomizer=(\d+) map=(\d+),(\d+) party=(\d+) saveCounter=(\d+)')


def verify_prompt(frame, language):
    # Fixed 4x renderer. Require the selection arrow on No and a readable prompt.
    if frame.size != (1280, 720):
        raise ValueError(f'Unexpected native viewport {frame.size}')

    def ink(box):
        area = frame.crop(box)
        return sum(n for n, rgb in area.getcolors(area.width * area.height) if max(rgb) < 170)

    if ink((256, 204, 284, 260)) or ink((256, 265, 284, 320)) < 300:
        raise ValueError('Expected No to be the default selection')
    if ink((245, 515, 1000, 605)) < 3000:
        raise ValueError('Missing deletion prompt')
    if ink((265, 601, 858, 642)) < 1400:
        raise ValueError('Missing warning about irreversible deletion')
    if frame.getpixel((180, 60))[1] > 100:
        raise ValueError('Unexpected bright background')
    # The Portuguese sentence extends beyond the English question mark.
    if bool(ink((865, 515, 945, 582))) != (language == 'ptbr'):
        raise ValueError(f'Unexpected prompt width for {language}')


def run(exe, out, tmp, keys, frames, label, *, xinput=False):
    trace = tmp / 'keys.txt'
    trace.write_text(''.join(f'{t} {t+3} {key:x}\n' for t,key in keys), encoding='ascii')
    bmp = tmp / (label+'.bmp')
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
               FIRERED_PC_SAVE_DIR=str(tmp), FIRERED_PC_TEST_FRAMES=str(frames),
               FIRERED_PC_TEST_FAST='1', FIRERED_PC_TEST_INPUT=str(trace),
               FIRERED_PC_SCREENSHOT=str(bmp))
    if xinput:
        env['FIRERED_PC_TEST_XINPUT'] = '1'
    else:
        env.pop('FIRERED_PC_TEST_XINPUT', None)
    proc = subprocess.run([exe], cwd=tmp, env=env, capture_output=True, timeout=90)
    log = (proc.stdout + proc.stderr).decode(errors='replace')
    (out / (label+'.log')).write_text(log, encoding='utf8')
    proc.check_returncode()
    if label == 'cancel':
        if 'Soft Reset called. Exiting.' not in log:
            raise ValueError('B did not trigger the expected desktop soft reset')
        return
    if f'completed: {frames} frames' not in log:
        raise ValueError(f'Incomplete {label}')
    with Image.open(bmp) as shot:
        frame = shot.convert('RGB')
        if frame.getcolors(3) is not None:
            raise ValueError(f'Empty frame in {label}')
        frame.save(out / (label+'.png'))
        if label == 'prompt':
            verify_prompt(frame, out.name)
    state = STATE.search(log)
    if not state or int(state[5]) == 0 or int(state[6]) == 0:
        raise ValueError(f'No saved team for {label}')
    return list(map(int, state.groups()))


def check(exe, out, source):
    out.mkdir(parents=True, exist_ok=True)
    original = source.read_bytes()
    if len(original) != 131072:
        raise ValueError('Expected a 128 KiB save')
    with TemporaryDirectory(prefix='gworld-cancel-') as temp:
        tmp = Path(temp)
        save = tmp / 'firered-386.sav'
        save.write_bytes(original)
        states = {}
        for name, trace, frames in [('prompt', PROMPT, 650),
                                    ('cancel', PROMPT + [(700, 2)], 900),
                                    ('reload', CONTINUE, 2200)]:
            states[name] = run(exe, out, tmp, trace, frames, name)
            if save.read_bytes() != original or source.read_bytes() != original:
                raise ValueError(f'Save changed after {name}')
        if states['prompt'] != states['reload']:
            raise ValueError(f'Reload mismatch {states}')
        return states['reload']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux','windows'], required=True)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    exe = GAME / 'output/pc' / args.platform / ('pokemon-g-world.exe' if args.platform == 'windows' else 'pokemon-g-world')
    out = GAME / 'output/native-cancel-save' / args.platform
    result = {'executable_sha256': sha256(exe.read_bytes()).hexdigest()}
    for lang in ('en','ptbr'):
        result[lang] = check(exe, out / lang, getattr(args, lang))
        print('PASS', args.platform, lang, result[lang], flush=True)
    (out / 'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
