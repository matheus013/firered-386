"""Build a disposable native probe in WSL (--prepare), run on the target (--run).

Use --platform linux or windows. Requires the current build_native.py cache.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from test_breeding import FIXTURE

GAME = Path(__file__).resolve().parents[1]


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one {old!r}')
    return text.replace(old, new)


def native_fixture():
    code = FIXTURE
    # Native platform time uses SDL ticks instead of VBlanks. Exercise the
    # actual production clock and relaunch the process for the save check.
    code = code[:code.index('    static u16 idleFrames;')] + code[code.index('    SetSaveBlocksPointers();'):]
    code = code[:code.index('    PlayTimeCounter_Start();')] + r'''
    PlayTimeCounter_Start();
    gMain.newKeys = 0;
    SDL_Delay(1020);
    PlayTimeCounter_Update();
    VERIFY(PerfectEggSeconds()==0);
    gMain.newKeys = A_BUTTON;
    PlayTimeCounter_Update();
    gMain.newKeys = 0;
    for (unsigned frames=0; frames<3600; ++frames)
        PlayTimeCounter_Update();
    VERIFY(PerfectEggSeconds()==0);
    SetPerfectEggSeconds(3598);
    VERIFY(TrySavingData(SAVE_NORMAL)==SAVE_STATUS_OK);
    exit(41);
checkTimer:
    PlayTimeCounter_Start();
    gMain.newKeys = A_BUTTON;
    PlayTimeCounter_Update();
    gMain.newKeys = 0;
''' + code.split('checkTimer:\n', 1)[1]
    if code.count('Daycare_TickPerfectEgg();') != 2:
        raise ValueError("Unexpected GBA timing probe")
    code = code.replace('Daycare_TickPerfectEgg();', 'SDL_Delay(1020);\n    PlayTimeCounter_Update();')
    code = replace_once(code, 'gBreedResult = 0xBEE00000 | __LINE__; return;',
                        'fprintf(stderr,"Failed validation line %d\\n",__LINE__); exit(42);')
    code = replace_once(code, 'gBreedResult = 0xBEE00000;', 'exit(43);')
    return '\n#include <stdio.h>\nextern void SDL_Delay(u32);\nextern void exit(int);\n' + code


def prepare(platform, exe, game):
    from test_dewford_journey import CACHE
    from test_native_encounters import compile_probe, digest
    source = CACHE / ('native-' + platform) / 'source'
    if digest(source.parent / game.name) != digest(game):
        raise ValueError('Cache does not match the target')
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / 'src').mkdir()
        main = (source / 'src/main.c').read_text()
        main = replace_once(main, 'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);',
                            'extern void BreedProbe(void); SetMainCallback2(BreedProbe);')
        (work / 'src/main.c').write_text(main)
        (work / 'src/daycare.c').write_text((source / 'src/daycare.c').read_text() + native_fixture())
        compile_probe(work, exe, platform, source, encounters=False)
        exe.with_suffix('.json').write_text(json.dumps([digest(game), digest(exe)]))


def run(exe, game):
    from hashlib import sha256
    hashes = [sha256(path.read_bytes()).hexdigest() for path in (game,exe)]
    if json.loads(exe.with_suffix('.json').read_text()) != hashes:
        raise ValueError('Build or probe has changed')
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_SAVE_DIR=tmp, FIRERED_PC_TEST_FRAMES='500', FIRERED_PC_TEST_FAST='1')
        for phase, expected in [('save', 41), ('reload', 43)]:
            proc = subprocess.run([exe], cwd=tmp, env=env, timeout=25)
            if proc.returncode != expected:
                raise RuntimeError(f'{phase} returned {proc.returncode}, expected {expected}')
            print(f'PASS {phase} {exe.parent.name}',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux','windows'], required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--prepare',action='store_true')
    action.add_argument('--run',action='store_true')
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    folder = GAME / 'output/native-breeding' / args.platform
    folder.mkdir(parents=True,exist_ok=True)
    probe = folder / ('breed-probe'+suffix)
    release = GAME / 'output/pc' / args.platform / ('pokemon-g-world'+suffix)
    if args.prepare:
        prepare(args.platform, probe, release)
    else:
        run(probe, release)
