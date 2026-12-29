"""Capture real dex registration screens in a disposable mGBA build."""
import argparse
from pathlib import Path
import subprocess
from png_util import read_png

GAME = Path(__file__).resolve().parents[1]
BOOT = """
#include "new_game.h"
#include "string_util.h"
#include "gflib.h"
#include "game_settings.h"
#include "event_data.h"
#include "pokedex.h"
#include "pokemon.h"
#include "constants/species.h"
extern void CB2_PokedexScreen(void);
EWRAM_DATA volatile u32 gDexCase = 0;
static void DexBoot(void)
{
    static const u16 mons[] = {SPECIES_MEOWTH, SPECIES_AZUMARILL, SPECIES_SNORLAX, SPECIES_PIKACHU};
    static const u8 name[] = _("TEST");
    if (!gDexCase) return;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    NewGameInitData();
    EnableNationalPokedex();
    if (gDexCase <= 4) GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);
    ResetBgsAndClearDma3BusyFlags(TRUE);
    DexScreen_RegisterMonToPokedex(mons[(gDexCase - 1) % 4]);
    SetMainCallback2(CB2_PokedexScreen);
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == GAME or not (build / 'pokefirered.elf').is_file():
        parser.error('Use a disposable compiled copy')
    out = build / 'dex106'
    out.mkdir(exist_ok=True)
    code = (GAME / 'src/main.c').read_text()
    anchor = 'static void InitMainCallbacks(void)\n{'
    assert code.count(anchor) == 1
    code = code.replace(anchor, BOOT + anchor).replace(
        'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);', 'SetMainCallback2(DexBoot);')
    (build / 'src/main.c').write_text(code)
    with (out / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    symbols = subprocess.check_output(['arm-none-eabi-nm', 'pokefirered.elf'], cwd=build, text=True)
    address = next(line.split()[0] for line in symbols.splitlines() if line.endswith(' gDexCase'))
    runner = (GAME / 'scripts/summary_nature_smoke.c').read_text()
    runner = runner[:runner.index('    for (unsigned set')] + """
    for (unsigned i = 0; i < 8; i++) {
        char label[32];
        core->reset(core); Frames(400); core->busWrite32(core, addrCase, i+1); Frames(550);
        snprintf(label, sizeof label, "entry-%u", i);
        Shot(argv[2], label, pixels);
    }
""" + runner[runner.index('    core->deinit'):]
    (out / 'runner.c').write_text(runner)
    subprocess.run(['gcc', '-O2', '-I', str(GAME / 'scripts'), str(out / 'runner.c'),
                    '-o', str(out / 'runner'), '-lmgba', '-lpng'], check=True)
    with (out / 'emulator.log').open('w') as log:
        subprocess.run([str(out / 'runner'), str(build / 'pokefirered.gba'), str(out / 'dex'),
                        '0x'+address], stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
    for i in range(8):
        pixels = read_png(out / f'dex-entry-{i}.png')
        assert len({tuple(c) if isinstance(c, list) else c for row in pixels for c in row}) > 16
    print("PASS 8 registration captures")


if __name__ == '__main__':
    main()
