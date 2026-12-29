"""Link the GBA dex fixture with each native target. Use --prepare on Linux and --run on Windows."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from test_dewford_journey import CACHE
from test_dex106 import BOOT, GAME
from test_native_encounters import compile_probe, digest


def prepare(platform, exe, game, boot=None, callback="DexBoot"):
    src = CACHE / ('native-' + platform) / 'source'
    if digest(src.parent / game.name) != digest(game):
        raise ValueError('Mismatched native cache')
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / 'src').mkdir()
        code = (src / 'src/main.c').read_text()
        marker = 'static void InitMainCallbacks(void)\n{'
        assert code.count(marker) == 1
        if boot is None:
            boot = BOOT.replace('if (!gDexCase) return;', 'gDexCase = atoi(getenv("DEX_CASE"));')
        code = code.replace(marker, 'extern char *getenv(const char *);\n' + boot + marker)
        code = code.replace('SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);', f'SetMainCallback2({callback});')
        (work / 'src/main.c').write_text(code)
        compile_probe(work, exe, platform, src, encounters=False)
        hashes = [digest(game), digest(exe)]
        exe.with_suffix('.json').write_text(json.dumps(hashes))


def run(exe, game):
    if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
        raise ValueError('Probe or release changed since linking')
    with tempfile.TemporaryDirectory() as temp:
        # Ignore physical controller input during deterministic captures.
        keys = Path(temp) / 'keys.txt'
        keys.write_text('0 1 0\n', encoding='ascii')
        shots = set()
        for i in (1, 5):
            bmp = exe.parent / f'dex-{i}.bmp'
            bmp.unlink(missing_ok=True)
            env = dict(os.environ, DEX_CASE=str(i), FIRERED_PC_TEST_INPUT=str(keys), SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                       FIRERED_PC_TEST_FRAMES='650', FIRERED_PC_TEST_FAST='1', FIRERED_PC_SAVE_DIR=temp,
                       FIRERED_PC_SCREENSHOT=str(bmp))
            subprocess.run([exe], cwd=temp, env=env, check=True, timeout=90)
            with Image.open(bmp) as shot:
                if shot.convert('RGB').getcolors(15) is not None:
                    raise ValueError('Empty frame')
                shot.save(bmp.with_suffix('.png'))
            shots.add(digest(bmp))
        if len(shots) != 2:
            raise ValueError('Identical language frames')
        print('PASS dex EN and PT-BR frames')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--prepare', action='store_true')
    action.add_argument('--run', action='store_true')
    args = parser.parse_args()
    folder = GAME / 'output/native-encounters' / args.platform
    folder.mkdir(parents=True, exist_ok=True)
    suffix = '.exe' if args.platform == 'windows' else ''
    game = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
    exe = folder / ('dex-probe' + suffix)
    if not args.run:
        prepare(args.platform, exe, game)
    if not args.prepare:
        run(exe, game)
