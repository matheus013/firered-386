"""Exercise the deposit submenu with a full box and the final party member.

Prepare on WSL using --prepare; run without it on each native target.
This fixture starts inside Deposit, independently of the field PC guard.
"""
import argparse
import json
import os
from unittest.mock import patch

from PIL import Image, ImageChops

from test_native_dex import prepare, digest
from test_native_wild import GAME, capture

BOOT = r"""
#include "new_game.h"
#include "malloc.h"
#include "pokemon.h"
#include "pokemon_storage_system_internal.h"
#include "game_settings.h"
#include "load_save.h"
#include "string_util.h"
#include "random.h"
extern int atexit(void (*function)(void));
extern int printf(const char *format, ...);
static void StorageIdle(void) {}
static void ObserveStorage(void)
{
    unsigned i, n = 0;
    for (i = 0; i < IN_BOX_COUNT; i++)
        if (GetBoxMonData(GetBoxedMonPtr(0,i), MON_DATA_SPECIES) == SPECIES_SNORLAX)
            n++;
    printf("Storage state=%u lead=%u reserve=%u occupied=%u\n",
            gStorage ? (unsigned)gStorage->state : 999,
            (unsigned)GetMonData(&gPlayerParty[0], MON_DATA_SPECIES),
            (unsigned)GetMonData(&gPlayerParty[1], MON_DATA_SPECIES), n);
}
static void StorageBoot(void)
{
    static const u8 name[] = _("WWWWWWW");
    unsigned i;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    NewGameInitData();
    InitHeap(gHeap, HEAP_SIZE);
    SeedRng(721);
    GameSettings_SetLanguage(getenv("BOX_PT") ? GAME_LANGUAGE_PTBR : GAME_LANGUAGE_EN);
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    gMain.savedCallback = StorageIdle;
    CreateMon(&gPlayerParty[0], SPECIES_PIKACHU, 50, 31, TRUE, 123, OT_ID_PLAYER_ID, 0);
    if (getenv("BOX_FULL"))
    {
        CreateMon(&gPlayerParty[1], SPECIES_CLEFABLE, 50, 31, TRUE, 456, OT_ID_PLAYER_ID, 0);
        for (i = 0; i < IN_BOX_COUNT; i++)
            CreateBoxMon(GetBoxedMonPtr(0,i), SPECIES_SNORLAX, 50, 31, TRUE, 1000 + i, OT_ID_PLAYER_ID, 0);
    }
    CalculatePlayerPartyCount();
    atexit(ObserveStorage);
    EnterPokeStorage(OPTION_DEPOSIT);
}
"""


def verify(base):
    for case in ('last', 'full'):
        # These are menu states in Task_OnSelectedMon and Task_DepositMenu.
        warning = 6 if case == 'last' else 4
        expected = 'lead=25 reserve=0 occupied=0' if case == 'last' else 'lead=25 reserve=36 occupied=30'
        for lang in ('en', 'ptbr'):
            for suffix, state in [('', warning), ('-return', 0)]:
                log = (base / f'{case}-{lang}{suffix}.log').read_text(errors='replace')
                if f'Storage state={state} {expected}' not in log:
                    raise ValueError(f'{case}-{lang}{suffix}: unexpected menu state or party/box contents')
        with Image.open(base / f'{case}-en.png') as en, Image.open(base / f'{case}-ptbr.png') as pt:
            # Only the warning region matters, not the translated box header.
            footer = (500, 575, 1090, 657)
            if not ImageChops.difference(en.convert('RGB'), pt.convert('RGB')).crop(footer).getbbox():
                raise ValueError(f'{case}: missing bilingual warning')
        print('PASS', base.name, case, 'EN/PT-BR warning, cancel, team and box')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    base = GAME / 'output/native-deposit' / args.platform
    base.mkdir(parents=True, exist_ok=True)
    exe = base / ('deposit-probe' + suffix)
    game = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
    if args.prepare:
        prepare(args.platform, exe, game, BOOT, 'StorageBoot')
        return
    if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
        raise ValueError('Probe or game changed')
    for lang in ('en', 'ptbr'):
        for case in ('last', 'full'):
            with patch.dict(os.environ):
                for key in ('BOX_PT', 'BOX_FULL'):
                    os.environ.pop(key, None)
                if lang == 'ptbr':
                    os.environ['BOX_PT'] = '1'
                if case == 'full':
                    os.environ['BOX_FULL'] = '1'
                name = f'{case}-{lang}'
                events = [(530, 1)] + ([(610, 1)] if case == 'full' else [])
                capture(exe, 690, name, events)
                # B clears the warning. A full box then returns to the picker.
                events.append((710, 2))
                if case == 'full':
                    events.append((765, 2))
                capture(exe, 835, name + '-return', events)
    verify(base)


if __name__ == '__main__':
    main()
