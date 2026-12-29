"""Check the Alpha tag on normal and shiny party members in the real summary UI."""
import argparse
from pathlib import Path
import subprocess

from png_util import read_png

GAME = Path(__file__).resolve().parents[1]
BOOT = """
#include "new_game.h"
#include "pokemon.h"
#include "pokemon_summary_screen.h"
#include "string_util.h"
#include "random.h"
#include "game_settings.h"

EWRAM_DATA volatile u32 gSummaryNatureCase = 0;
static void SummaryIdle(void) {}
static void AlphaSummaryBoot(void)
{
    static const u8 name[] = _("TEST");
    u8 slot;
    u32 pid;
    if (!gSummaryNatureCase) return;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    NewGameInitData();
    if (gSummaryNatureCase == 2)
        GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    pid = T1_READ_32(gSaveBlock2Ptr->playerTrainerId);
    for (slot = 0; slot < 5; slot++)
    {
        struct Pokemon mon;
        CreateMon(&mon, SPECIES_PIKACHU, 50, 31, TRUE,
                  slot == 2 || slot == 3 ? pid : pid ^ 0x01000000, OT_ID_PLAYER_ID, 0);
        if (slot == 1 || slot == 3)
        {
            SeedRng(1);
            ApplyAlphaTraits(&mon, 3);
        }
        GiveMonToPlayer(&mon);
    }
    ShowPokemonSummaryScreen(gPlayerParty, 0, 4, SummaryIdle, PSS_MODE_NORMAL);
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == GAME or not (build / 'pokefirered.elf').is_file():
        parser.error('Use a disposable compiled copy')
    out = build / ('summary-before' if args.baseline else 'summary-after')
    out.mkdir(exist_ok=True)
    code = (GAME / 'src/main.c').read_text()
    anchor = 'static void InitMainCallbacks(void)\n{'
    assert code.count(anchor) == 1
    code = code.replace(anchor, BOOT + anchor).replace(
        'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);', 'SetMainCallback2(AlphaSummaryBoot);')
    (build / 'src/main.c').write_text(code)
    with (out / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    symbols = subprocess.check_output(['arm-none-eabi-nm', 'pokefirered.elf'], cwd=build, text=True)
    address = next(line.split()[0] for line in symbols.splitlines() if line.endswith(' gSummaryNatureCase'))
    # Reuse the summary party navigation runner, staying on the info tab.
    runner = (GAME / 'scripts/summary_nature_smoke.c').read_text()
    runner = runner.replace('set < 5', 'set < 2').replace('Key(1u << 4);', '').replace('nature-', 'slot-')
    (out / 'runner.c').write_text(runner)
    subprocess.run(['gcc', '-O2', '-I', str(GAME / 'scripts'), str(out / 'runner.c'),
                    '-o', str(out / 'runner'), '-lmgba', '-lpng'], check=True)
    with (out / 'emulator.log').open('w') as log:
        subprocess.run([str(out / 'runner'), str(build / 'pokefirered.gba'), str(out / 'summary'),
                        '0x'+address], stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
    for start in (0, 5):
        shots = [read_png(out / f'summary-slot-{i:02}.png') for i in range(start, start+5)]
        # The portrait bobs between slots. Compare the complete information pane.
        assert [r[120:] for r in shots[0]] == [r[120:] for r in shots[4]], 'Alpha label persisted on switching back to ordinary mon'
        assert shots[0][36][105] != shots[2][36][105], 'Missing shiny star'
        for pair in (0, 2):
            normal, alpha = shots[pair:pair+2]
            diff = [(x, y) for y in range(160) for x in range(120, 240) if normal[y][x] != alpha[y][x]]
            if args.baseline:
                assert not diff
            else:
                assert len(diff) > 50 and all(198 <= x < 237 and 21 <= y < 36 for x, y in diff), diff[:10]
    print('PASS EN/PT: ordinary, Alpha, shiny, shiny Alpha and ordinary again')


if __name__ == '__main__':
    main()
