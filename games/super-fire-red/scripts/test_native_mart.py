"""Bilingual Viridian Mart refusal and cancellation, using native disposable builds."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops

from test_dewford_journey import CACHE
from test_native_encounters import GAME, compile_probe, digest

BOOT = r"""
#include "new_game.h"
#include "nuzlocke.h"
#include "game_settings.h"
#include "pokemon.h"
#include "string_util.h"
#include "event_data.h"
#include "item.h"
#include "money.h"
#include "script.h"
#include "constants/items.h"
#include "constants/maps.h"
extern char *getenv(const char *);
extern int printf(const char *, ...);
extern int atexit(void (*function)(void));
extern int ShopPage(void);

static void ReportShop(void)
{
    printf("Shop page=%d money=%u balls=%u locked=%d script=%d\n", ShopPage(),
        (unsigned)GetMoney(&gSaveBlock1Ptr->money),
        (unsigned)BagGetQuantityByItemId(ITEM_POKE_BALL),
        ArePlayerFieldControlsLocked(), ScriptContext_IsEnabled());
}
static void ShopBoot(void)
{
    static const u8 name[] = _("WWWWWWW");
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    SetMainCallback2(CB2_NewGame);
}
void ProbeShopSetup(void)
{
    Nuzlocke_ChooseMode(GAME_MODE_NORMAL);
    GameSettings_SetLanguage(getenv("MART_PT") ? GAME_LANGUAGE_PTBR : GAME_LANGUAGE_EN);
    FlagSet(FLAG_SYS_POKEDEX_GET);
    VarSet(VAR_MAP_SCENE_VIRIDIAN_CITY_MART, 2);
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    SetMoney(&gSaveBlock1Ptr->money, 1);
    CreateMon(&gPlayerParty[0], SPECIES_BULBASAUR, 5, 15, TRUE, 11, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();
    SetWarpDestination(MAP_GROUP(MAP_VIRIDIAN_CITY_MART), MAP_NUM(MAP_VIRIDIAN_CITY_MART), -1, 4, 3);
    WarpIntoMap();
    atexit(ReportShop);
}
"""
SHOP = r"""
int ShopPage(void)
{
    if (FuncIsActiveTask(Task_ShopMenu)) return 1;
    if (FuncIsActiveTask(Task_BuyMenu)) return 2;
    return 0;
}
"""


def prepare(platform, exe, game):
    src = CACHE / ('native-' + platform) / 'source'
    if digest(src.parent / game.name) != digest(game):
        raise ValueError('Mismatched native cache')
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / 'src').mkdir()
        marker = 'static void InitMainCallbacks(void)\n{'
        files = {
            'main.c': [(marker, BOOT + marker),
                       ('SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);', 'SetMainCallback2(ShopBoot);')],
            'overworld.c': [('    NewGameInitData();\n    ResetInitialPlayerAvatarState();',
                             '    extern void ProbeShopSetup(void);\n    NewGameInitData();\n    ProbeShopSetup();\n    ResetInitialPlayerAvatarState();')],
            'shop.c': [('                BuyMenuDisplayMessage(taskId, gText_YouDontHaveMoney, BuyMenuReturnToItemList);',
                        '                extern int printf(const char *, ...);\n                printf("Rejected item=%u price=%u\\n", (unsigned)itemId, (unsigned)sShopData.itemPrice);\n                BuyMenuDisplayMessage(taskId, gText_YouDontHaveMoney, BuyMenuReturnToItemList);')],
        }
        for name, edits in files.items():
            code = (src/'src'/name).read_text()
            for old, new in edits:
                if code.count(old) != 1:
                    raise ValueError(f'Invalid hook in {name}: {old}')
                code = code.replace(old, new)
            (work/'src'/name).write_text(code + (SHOP if name == 'shop.c' else ''))
        compile_probe(work, exe, platform, src, encounters=False)
    exe.with_suffix('.json').write_text(json.dumps([digest(game), digest(exe)]))


def capture(exe, lang, name, frames, keys):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'keys'
        path.write_text(''.join(f'{i} {i+3} {button:x}\n' for i,button in keys))
        bmp = Path(tmp)/'shot.bmp'
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_TEST_FRAMES=str(frames), FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_TEST_INPUT=str(path), FIRERED_PC_SAVE_DIR=tmp,
                   FIRERED_PC_SCREENSHOT=str(bmp))
        env.pop('MART_PT', None)
        if lang == 'ptbr':
            env['MART_PT'] = '1'
        proc = subprocess.run([exe], cwd=tmp, env=env, capture_output=True, timeout=90)
        log = (proc.stdout + proc.stderr).decode(errors='replace')
        (exe.parent/f'{name}-{lang}.log').write_text(log, encoding='utf8')
        proc.check_returncode()
        with Image.open(bmp) as image:
            shot = image.convert('RGB')
        if shot.getcolors(15) is not None:
            raise ValueError(f'Empty {name}-{lang}')
        shot.save(exe.parent/f'{name}-{lang}.png')


def verify(base):
    # The real clerk sells a Poké Ball (item 4) for 200. An attempted
    # purchase with 1 must reach the denial branch exactly once.
    for name, page, locked in [('refusal', 0, 1), ('list', 2, 1), ('menu', 1, 1), ('exit', 0, 0)]:
        for lang in ('ptbr', 'en'):
            log = (base/f'{name}-{lang}.log').read_text(encoding='utf8')
            expected = f'Shop page={page} money=1 balls=0 locked={locked} script=0'
            if log.count('Rejected item=4 price=200') != 1 or expected not in log:
                raise ValueError(f'{name}-{lang} did not preserve the balance, stock or expected shop state')
        if name != 'exit':
            # Compare the dialog itself, ignoring the top money label.
            with Image.open(base/f'{name}-en.png') as en, Image.open(base/f'{name}-ptbr.png') as pt:
                if not ImageChops.difference(en, pt).crop((180, 498, 1080, 662)).getbbox():
                    raise ValueError(f'{name}: expected distinct localized text')
        print('PASS', base.name, name, 'EN/PT-BR', expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    base = GAME / 'output/native-mart' / args.platform
    base.mkdir(parents=True, exist_ok=True)
    exe = base / ('mart-probe' + suffix)
    game = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
    if args.prepare:
        prepare(args.platform, exe, game)
        return
    if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
        raise ValueError('Probe or game changed')
    for lang in ('ptbr','en'):
        keys = [(300, 0x20), (330, 1), (480, 1), (660, 1)]
        capture(exe, lang, 'refusal', 780, keys)
        keys.extend([(810, 2)])
        capture(exe, lang, 'list', 890, keys)
        keys.extend([(910, 2)])
        capture(exe, lang, 'menu', 1160, keys)
        keys.extend([(1180, 2), (1300, 2)])
        capture(exe, lang, 'exit', 1430, keys)
    verify(base)


if __name__ == '__main__':
    main()
