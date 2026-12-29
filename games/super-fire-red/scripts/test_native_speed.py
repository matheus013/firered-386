"""Exercise the desktop speed row with button input, in an isolated Options menu."""
import argparse
from pathlib import Path
import os
import subprocess
import tempfile

from PIL import Image
from test_native_dex import prepare, GAME
from test_native_ui import BOOT_NATIVE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform',choices=['linux','windows'],required=True)
    parser.add_argument('--prepare',action='store_true')
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    folder = GAME/'output/native-encounters'/args.platform
    exe = folder/('speed'+suffix)
    game = GAME/'output/pc'/args.platform/('pokemon-g-world'+suffix)
    if args.prepare:
        boot = BOOT_NATIVE.replace('static void AuditReturn(void) {}', '''
static void AuditReturn(void)
{
    exit(Platform_GetSetting(PLATFORM_SETTING_FAST_FORWARD) == 9 ? 0 : 21);
}''')
        prepare(args.platform,exe,game,boot,'AuditStart')
        return
    for language,buttons in [('ptbr',20),('en',4)]:
        with tempfile.TemporaryDirectory() as tmp:
            keys = Path(tmp)/'keys.txt'
            bmp = Path(tmp)/'screen.bmp'
            # Up twice from text speed, then left once to wrap from 1x to 10x.
            keys.write_text('220 223 40\n248 251 40\n280 283 20\n')
            env = dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',
                       UI_BUTTONS=str(buttons),FIRERED_PC_SAVE_DIR=tmp,
                       FIRERED_PC_TEST_FRAMES='312',FIRERED_PC_TEST_FAST='1',
                       FIRERED_PC_TEST_INPUT=str(keys),FIRERED_PC_SCREENSHOT=str(bmp))
            subprocess.run([exe],env=env,cwd=tmp,check=True,timeout=50)
            with Image.open(bmp) as shot:
                shot.save(folder/f'speed-{language}.png')
            bmp.unlink()
            keys.write_text(keys.read_text()+'320 323 1\n')
            env['FIRERED_PC_TEST_FRAMES']='500'
            subprocess.run([exe],env=env,cwd=tmp,check=True,timeout=50)
            if bmp.exists():
                raise RuntimeError('Menu never returned')
            print('PASS',language,'Options -> 10x',flush=True)


if __name__ == '__main__':
    main()
