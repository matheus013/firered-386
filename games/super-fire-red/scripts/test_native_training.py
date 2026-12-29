"""Instrument disposable desktop builds and drive Viridian PC training via ReadKeys.

Linux can run both steps. For Windows cross-compile with --prepare on Linux,
then use --run on Windows with the same output/pc and output/native-training.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image

from test_dewford_journey import CACHE
from test_native_encounters import GAME, compile_probe, digest


def prepare(platform, exe, game):
    src = CACHE / ('native-' + platform) / 'source'
    if digest(src.parent / game.name) != digest(game):
        raise ValueError('Mismatched native cache')
    fixture = Path(__file__).with_name('native_training_probe.inc').read_text()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / 'src').mkdir()
        replacements = {
            'main.c': {
                'static void InitMainCallbacks(void)\n{': fixture + '\nstatic void InitMainCallbacks(void)\n{',
                'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);': 'SetMainCallback2(TrainingBoot);',
                'u16 keyInput = Platform_GetKeyInput();': 'u16 keyInput = ProbeTrainingKeys();',
            },
            'overworld.c': {
                '    NewGameInitData();\n    ResetInitialPlayerAvatarState();':
                    '    extern void ProbeTrainingParty(void);\n    NewGameInitData();\n'
                    '    ProbeTrainingParty();\n    ResetInitialPlayerAvatarState();',
            },
            'script_menu.c': {},
            'training_screen.c': {},
        }
        observers = {
            'script_menu.c': 'int ProbePcActive(void) { return FuncIsActiveTask(Task_MultichoiceMenu_HandleInput); }',
            'training_screen.c': 'int ProbeTrainingPage(void) { return sTraining ? sTraining->page : -1; }',
        }
        for name, edits in replacements.items():
            code = (src / 'src' / name).read_text()
            for marker, replacement in edits.items():
                if code.count(marker) != 1:
                    raise ValueError(f'Missing or ambiguous hook in {name}: {marker}')
                code = code.replace(marker, replacement)
            (work / 'src' / name).write_text(code + '\n' + observers.get(name, '') + '\n')
        compile_probe(work, exe, platform, src, encounters=False)
    exe.with_suffix('.json').write_text(json.dumps([digest(game), digest(exe)]))


def run(exe, game):
    hashes = [digest(game), digest(exe)]
    if json.loads(exe.with_suffix('.json').read_text()) != hashes:
        raise ValueError('Probe or release changed since linking')
    results = {}
    for hardcore in (False, True):
        frames = set()
        for ptbr in (False, True):
            label = ('hardcore' if hardcore else 'normal') + ('-ptbr' if ptbr else '-en')
            with tempfile.TemporaryDirectory() as save:
                bmp = Path(save) / 'training.bmp'
                env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                           FIRERED_PC_TEST_FRAMES='1400', FIRERED_PC_TEST_FAST='1',
                           FIRERED_PC_SAVE_DIR=save, FIRERED_PC_SCREENSHOT=str(bmp))
                env.pop('GW_HARDCORE', None)
                env.pop('GW_PTBR', None)
                if hardcore:
                    env['GW_HARDCORE'] = '1'
                if ptbr:
                    env['GW_PTBR'] = '1'
                proc = subprocess.run([exe], cwd=save, env=env, capture_output=True, timeout=90)
                log = (proc.stdout + proc.stderr).decode(errors='replace')
                (exe.parent / (label + '.log')).write_text(log, encoding='utf8')
                passed = f'PASS training mode={int(hardcore)} language={int(ptbr)} flags={31 if hardcore else 2}'
                if proc.returncode or passed not in log:
                    raise RuntimeError(f'{label} failed ({proc.returncode}): {log[-800:]}')
                with Image.open(bmp) as frame:
                    if frame.convert('RGB').getcolors(15) is not None:
                        raise ValueError('Empty frame')
                    frame.save(exe.parent / (label + '.png'))
                frames.add(digest(bmp))
                results[label] = passed
                print(label, passed)
        if len(frames) != 2:
            raise ValueError('Identical frames for both languages')
    if hashes != [digest(game), digest(exe)]:
        raise ValueError('Native binaries changed during test')
    (exe.parent / 'results.json').write_text(json.dumps(
        {'release_sha256': hashes[0], 'probe_sha256': hashes[1], 'results': results}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--prepare', action='store_true')
    action.add_argument('--run', action='store_true')
    args = parser.parse_args()
    folder = GAME / 'output/native-training' / args.platform
    folder.mkdir(parents=True, exist_ok=True)
    suffix = '.exe' if args.platform == 'windows' else ''
    game = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
    exe = folder / ('training-probe' + suffix)
    if not args.run:
        prepare(args.platform, exe, game)
    if not args.prepare:
        run(exe, game)

