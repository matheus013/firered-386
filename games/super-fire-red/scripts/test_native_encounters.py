"""Run shared mGBA encounter fixtures as instrumented native desktop programs.

Run after build_native.py, from a Linux checkout containing output/pc/PLATFORM.
For Windows, prepare on Linux with --platform windows --prepare, copy both
output/pc/windows and output/native-encounters/windows, then run this script
on Windows with python -X utf8 and --platform windows --run.
No source, release binary, build cache or existing save is overwritten.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

import test_dewford_journey as driver
import test_alpha_battle
import test_alpha_recovery
import test_kanto_safari_capture

GAME = Path(__file__).resolve().parents[1]
SUITES = {'alpha': test_alpha_battle, 'kanto': test_kanto_safari_capture, 'recovery': test_alpha_recovery}
PORT = r'''
#include <stdio.h>
#undef abs
#include <stdlib.h>
#include "save.h"
#include "load_save.h"
#include "fieldmap.h"
#include "pokemon.h"
#include "platform.h"
extern volatile u32 gPilotCase, gPilotStage;
extern volatile u16 gPilotKeys;
extern u8 gPilotResult[128];

static void NativeCapturedState(void)
{
    struct Pokemon *mon = &gPlayerParty[1];
    printf("Captured: %u,%u party=%u species=%u pid=%u hp=%u/%u alpha=%u\n",
        gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum,
        gPlayerPartyCount, GetMonData(mon, MON_DATA_SPECIES),
        GetMonData(mon, MON_DATA_PERSONALITY), mon->hp, mon->maxHP, IsAlphaMon(mon));
    fflush(stdout);
}

static void NativeEncounterTick(void)
{
    if (!gPilotCase)
    {
        const char *value = getenv("GW_CASE");
        if (!value) exit(2);
        gPilotCase = atoi(value);
        if (getenv("GW_RELOAD"))
        {
            SetSaveBlocksPointers();
            if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK) exit(4);
            NativeCapturedState();
            exit(0);
        }
    }
    CoastTick();
    if (gPilotStage == 3)
    {
        unsigned i;
        if (!getenv("GW_NO_CAPTURE"))
        {
            SaveMapView();
            if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK || !Platform_CommitSaveFile()) exit(3);
            NativeCapturedState();
        }
        printf("case=%u stage=3 text=", gPilotCase);
        for (i=0; i<128; i++) printf("%02x", gPilotResult[i]);
        printf("\n");
        fflush(stdout);
        exit(0);
    }
}
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_probe(work, dest, platform, source, encounters=True):
    windows = platform == 'windows'
    cache = source.parent
    sdk = cache.parent / 'sdl2-mingw/SDL2-2.30.11/i686-w64-mingw32'
    cc = 'i686-w64-mingw32-gcc' if windows else 'gcc'
    defines = '-DNONMATCHING -DPORTABLE -DPLATFORM_SDL2 -DRENDERER_EASY_DRAW -DFIRERED_DESKTOP -DFIRERED=1 -DREVISION=0 -DENGLISH=1 -DMODERN=1 -DUBFIX -D_REENTRANT'.split()
    flags = '-m32 -std=gnu99 -O2 -fcommon -fno-pie -fno-builtin -fno-strict-aliasing -ffunction-sections -fdata-sections -Wno-implicit-function-declaration -Wno-int-conversion -Wno-incompatible-pointer-types -Wno-attributes'.split()
    if windows:
        defines += ['-DSDL_MAIN_HANDLED']
        flags += ['-mno-ms-bitfields']
    includes = ['-iquote', 'include', '-iquote', 'src', '-I'+str(sdk/'include' if windows else '/usr/include/SDL2')]
    objects = (cache/'objects.rsp').read_text().splitlines()
    if encounters:
        main = work/'src/main.c'
        text = main.read_text().replace('    CoastTick();', '    NativeEncounterTick();')
        text = driver.replace_once(text, 'void CoastTick(void);', 'void CoastTick(void);\n'+PORT)
        text = driver.replace_once(text, 'u16 keyInput = Platform_GetKeyInput();', 'u16 keyInput = gPilotKeys;')
        main.write_text(text)
    for path in sorted((work/'src').glob('*.c')):
        name = 'src/' + path.name
        obj = 'src_' + path.name + '.o'
        index = objects.index(str(cache/'objects'/obj))
        data = subprocess.check_output([cc, *flags, *includes, *defines, '-E', path], cwd=source)
        data = subprocess.check_output(['tools/preproc/preproc', '-i', name, 'charmap.txt'], cwd=source, input=data)
        subprocess.run([cc,*flags,'-x','cpp-output','-c','-o',work/obj,'-'],cwd=source,input=data,check=True)
        objects[index] = str(work/obj)
    rsp = work/'objects.rsp'
    rsp.write_text('\n'.join(objects))
    link = ['-L'+str(sdk/'lib'),'-lSDL2','-lxinput9_1_0','-lws2_32','-lm'] if windows else ['-no-pie','-L/usr/lib/i386-linux-gnu','-lSDL2','-lm']
    linked = work / dest.name
    subprocess.run([cc,'-m32','-Wl,--gc-sections','-o',linked,'@'+str(rsp),*link],check=True,cwd=source)
    shutil.copy2(linked, dest)
    if windows:
        shutil.copy2(sdk/'bin/SDL2.dll',dest.parent/'SDL2.dll')


def verify_capture(state):
    if not re.search(r" party=2 species=[1-9][0-9]* ", state):
        raise RuntimeError(f"Expected a captured party member before save verification, got {state}")


def run_probe(exe, out, cases):
    def run_case(i):
        with tempfile.TemporaryDirectory() as save:
            env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                       FIRERED_PC_SAVE_DIR=save, FIRERED_PC_TEST_FRAMES='45000',
                       FIRERED_PC_TEST_FAST='1', GW_CASE=str(i))
            env.pop('GW_RELOAD', None)
            env.pop('GW_NO_CAPTURE', None)
            if exe.stem == 'recovery':
                env['GW_NO_CAPTURE'] = '1'
            def launch(suffix):
                proc = subprocess.run([exe], cwd=save, env=env, capture_output=True, timeout=240)
                log = (proc.stdout + proc.stderr).decode(errors='replace')
                (exe.parent / f'{exe.stem}-{i}{suffix}.log').write_text(log, encoding='utf8')
                proc.check_returncode()
                state = re.search(r'Captured: [^\r\n]+', log)
                if not state and exe.stem != 'recovery':
                    raise RuntimeError(f'{exe.name} case {i} {suffix} failed to return captured state')
                return log, state[0] if state else 'no capture'

            log, state = launch('')
            if exe.stem != 'recovery':
                verify_capture(state)
                env['GW_RELOAD'] = '1'
                _, reloaded = launch('-reload')
                assert state == reloaded, (state, reloaded)
                marked = exe.stem == 'alpha' and i != 6
                assert state.endswith(f'alpha={int(marked)}'), state
        row = re.search(rf'case={i} stage=3 text=([0-9a-f]{{256}})', log)
        if not row:
            raise RuntimeError(f'{exe.name} case {i} timed out')

        print(exe.name, i, state, 'reload OK' if exe.stem != 'recovery' else row[1][:60], flush=True)
        return row[0]

    with ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(run_case, range(1, cases+1)))
    (out/'emulator.log').write_text('\n'.join(records))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux','windows'], default='linux')
    parser.add_argument('--suite', choices=SUITES)
    parser.add_argument('--language', choices=['en','ptbr'], default='ptbr')
    phase = parser.add_mutually_exclusive_group()
    phase.add_argument('--prepare', action='store_true')
    phase.add_argument('--run', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        parser.error('These tests require Python assertions')
    target = GAME/'output/native-encounters'/args.platform/args.language
    target.mkdir(parents=True,exist_ok=True)
    cache = driver.CACHE/('native-'+args.platform)
    src = cache/'source'
    binaries = GAME/'output/pc'/args.platform
    manifest = json.loads((binaries/'build.json').read_text())
    suffix = '.exe' if args.platform=='windows' else ''
    if digest(binaries/('pokemon-g-world'+suffix)) != manifest['executable_sha256']:
        raise ValueError('Unexpected build manifest')
    instrument = driver.instrument
    for suite, module in SUITES.items():
        if args.suite and args.suite != suite:
            continue
        exe = target/(suite+suffix)
        def build_and_test(work, out, cases):
            if not args.run:
                if digest(cache/('pokemon-g-world'+suffix)) != manifest['executable_sha256']:
                    raise ValueError('Native build cache differs from release binary')
                compile_probe(work, exe, args.platform, src)
                (target/(suite+'.json')).write_text(json.dumps(dict(manifest,probe_sha256=digest(exe)),indent=2))
            if args.prepare:
                raise Prepared
            if json.loads((target/(suite+'.json')).read_text()) != dict(manifest,probe_sha256=digest(exe)):
                raise ValueError('Probe mismatch')
            run_probe(exe, out, cases)

        class Prepared(Exception):
            pass

        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)/'fixture'
            (work/'src').mkdir(parents=True)
            # The shared fixtures require a disposable directory marker.
            (work/'pokefirered.elf').touch()
            base = GAME if args.run else src
            units = [] if suite == 'kanto' else ['battle_script_commands.c']
            if suite == 'alpha':
                units += ['battle_main.c']
            if suite == 'recovery':
                units += ['battle_setup.c', 'battle_controller_player.c', 'item_use.c']
            for name in units:
                shutil.copy2(base/'src'/name, work/'src'/name)
            def inject(build, steps, origin):
                return instrument(build, steps, origin, source=base)
            fixture = work.parent/'native'
            (fixture/'src').mkdir(parents=True)
            (fixture/'hack-data').mkdir()
            shutil.copy2(base/'src/battle_controller_player.c',fixture/'src')
            shutil.copy2(GAME/'hack-data/region_pilot_trainers.json', fixture/'hack-data')
            # The Lake of Rage fixture replaces the natural encounter roll.
            # Run the production IV/Alpha assignment before recording base HP.
            intro = driver.replace_once(test_alpha_battle.INTRO,
                                        '        gPilotResult[20] = gEnemyParty[0].maxHP;',
                                        '''        if (gAlphaEncounter != ALPHA_NONE)
            ApplyAlphaTraits(&gEnemyParty[0], gAlphaStars);
        gPilotResult[20] = gEnemyParty[0].maxHP;''')
            try:
                with patch.object(test_alpha_battle, 'INTRO', intro), patch.object(driver,'GAME',fixture), patch.object(module,'run_cases',build_and_test), patch.object(driver,'instrument',inject), \
                        patch.object(sys, 'argv', [suite, str(work)] + (['--ptbr'] if args.language == 'ptbr' else [])):
                    module.main()
            except Prepared:
                print('Prepared',exe)
                continue
            print('PASS',suite,flush=True)


if __name__ == '__main__':
    if os.name == 'nt' and not sys.flags.utf8_mode:
        raise SystemExit(subprocess.call([sys.executable, '-X', 'utf8', *sys.argv]))
    main()
