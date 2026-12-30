"""Drive the real keyboard, then compare the confirmed name bytes in AuditReturn."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image
from test_native_dex import GAME, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=('windows','linux'), required=True)
    platform = parser.parse_args().platform
    suffix = '.exe' if platform == 'windows' else ''
    exe = GAME/'output/native-encounters'/platform/('ui-probe'+suffix)
    game = GAME/'output/pc'/platform/('pokemon-g-world'+suffix)
    if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
        raise ValueError('Stale keyboard probe')
    cases = {
        'tap': ([(1,3)], 'bb'),
        'acute': ([(1,40)], '02'),
        'tilde': ([(1,70)], '38'),
        'erase': ([(1,70),(2,3),(1,3)], 'bb'),
        'full': ([(1,3)]*6+[(1,70)], 'bb'*6+'38'),
    }
    # A, C, E, I, O, O, U. Check both keyboard pages with a full name.
    right, left, down = (16,3), (32,3), (128,3)
    hold = (1,40)
    route = [hold, right, right, hold, right, right, hold, left, left, down,
             hold, down, hold, (1,70), down, left, hold]
    cases.update(upper=(route,'0204065a0e3912'),
                 lower=([(4,3),(0,45)]+route,'17191b6f233b27'))
    for lang in ('en','ptbr'):
        for case, (events, expected) in cases.items():
            with tempfile.TemporaryDirectory() as tmp:
                keys = Path(tmp)/'keys.txt'
                bmp = Path(tmp)/'screen.bmp'
                env = dict(os.environ, UI_BUTTONS='84' if lang=='ptbr' else '68',
                           SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                           FIRERED_PC_TEST_INPUT=str(keys), FIRERED_PC_TEST_FAST='1',
                           FIRERED_PC_SAVE_DIR=tmp, FIRERED_PC_SCREENSHOT=str(bmp))
                trace = ''
                frame = 220
                for button, length in events:
                    trace += f'{frame} {frame+length} {button:x}\n'
                    frame += length+25
                keys.write_text(trace)
                subprocess.run([exe], cwd=tmp, env=dict(env,FIRERED_PC_TEST_FRAMES=str(frame)),
                               timeout=30, check=True)
                with Image.open(bmp) as im:
                    im.save(exe.parent/f'name-{lang}-{case}.png')
                if len(expected) < 14:
                    trace += f'{frame} {frame+3} 8\n'
                keys.write_text(trace+f'{frame+40} {frame+43} 1\n')
                plain = {'upper':'bbbdbfc3c9c9cf', 'lower':'d5d7d9dde3e3e9'}
                target = expected if lang=='ptbr' else plain.get(case, 'bb'*(len(expected)//2))
                env.update(UI_NAME_HEX=target+'ff', FIRERED_PC_TEST_FRAMES=str(frame+170))
                result = subprocess.run([exe], cwd=tmp, env=env, timeout=30)
                if result.returncode != 9:
                    raise AssertionError((lang, case, target, result.returncode))
                print(platform, lang, case, target, flush=True)


if __name__ == '__main__':
    main()
