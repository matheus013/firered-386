"""Bilingual Viridian Mart purchases, sales, refusals and exits in disposable builds."""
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
    printf("Potions=%u\n", (unsigned)BagGetQuantityByItemId(ITEM_POTION));
    printf("Town maps=%u\n", (unsigned)BagGetQuantityByItemId(ITEM_TOWN_MAP));
}
static void ShopBoot(void)
{
    static const u8 name[] = _("WWWWWWW");
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    SetMainCallback2(CB2_NewGame);
}
static bool8 ValidItemName(const u8 *name)
{
    u16 i;
    if (!name || name[0] == EOS)
        return FALSE;
    for (i = 1; i <= 12; i++)
        if (name[i] == EOS)
            return TRUE;
    return FALSE;
}
static void ProbeItemNames(void)
{
    static const u8 enPotion[] = _("POTION");
    static const u8 ptPotion[] = _("POÇÃO");
    u16 item, checked = 0;
    for (item = ITEM_POTION; item <= ITEM_MAX_REVIVE; item++)
    {
        u8 en[13], pt[13];
        const u8 *name;
        GameSettings_SetLanguage(GAME_LANGUAGE_EN);
        name = ItemId_GetName(item);
        if (!ValidItemName(name))
            break;
        CopyItemName(item, en);
        GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
        name = ItemId_GetName(item);
        if (!ValidItemName(name))
            break;
        CopyItemName(item, pt);
        if (!StringCompare(en, pt) || (item == ITEM_POTION &&
            (StringCompare(en, enPotion) || StringCompare(pt, ptPotion))))
            break;
        checked++;
    }
    printf("Medicine names checked=%u\n", (unsigned)checked);
    {
        static const struct { u16 item; u8 en[13]; u8 pt[13]; } names[] = {
            {ITEM_MASTER_BALL, _("MASTER BALL"), _("BOLA MESTRA")},
            {ITEM_ULTRA_BALL, _("ULTRA BALL"), _("ULTRA BOLA")},
            {ITEM_GREAT_BALL, _("GREAT BALL"), _("SUPER BOLA")},
            {ITEM_POKE_BALL, _("POKé BALL"), _("POKé BOLA")},
            {ITEM_SAFARI_BALL, _("SAFARI BALL"), _("BOLA SAFÁRI")},
            {ITEM_NET_BALL, _("NET BALL"), _("BOLA REDE")},
            {ITEM_DIVE_BALL, _("DIVE BALL"), _("BOLA SUB")},
            {ITEM_NEST_BALL, _("NEST BALL"), _("BOLA NINHO")},
            {ITEM_REPEAT_BALL, _("REPEAT BALL"), _("BOLA REPET.")},
            {ITEM_TIMER_BALL, _("TIMER BALL"), _("BOLA TEMPO")},
            {ITEM_LUXURY_BALL, _("LUXURY BALL"), _("BOLA LUXO")},
            {ITEM_PREMIER_BALL, _("PREMIER BALL"), _("BOLA PREMIER")},
            {ITEM_EXP_SHARE, _("EXP. SHARE"), _("EXP. EQUIPE")},
            {ITEM_TOWN_MAP, _("TOWN MAP"), _("MAPA")},
            {ITEM_BIKE_VOUCHER, _("BIKE VOUCHER"), _("VALE-BIKE")},
            {ITEM_BICYCLE, _("BICYCLE"), _("BICICLETA")},
            {ITEM_OLD_ROD, _("OLD ROD"), _("VARA VELHA")},
            {ITEM_GOOD_ROD, _("GOOD ROD"), _("VARA BOA")},
            {ITEM_SUPER_ROD, _("SUPER ROD"), _("SUPER VARA")}
        };
        for (checked = 0; checked < ARRAY_COUNT(names); checked++)
        {
            u8 en[13], pt[13];
            item = names[checked].item;
            GameSettings_SetLanguage(GAME_LANGUAGE_EN);
            if (!ValidItemName(ItemId_GetName(item)))
                break;
            CopyItemName(item, en);
            GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
            if (!ValidItemName(ItemId_GetName(item)))
                break;
            CopyItemName(item, pt);
            if (StringCompare(en, names[checked].en) || StringCompare(pt, names[checked].pt))
                break;
        }
        printf("Ball and key names checked=%u\n", (unsigned)checked);
    }
}
void ProbeShopSetup(void)
{
    Nuzlocke_ChooseMode(GAME_MODE_NORMAL);
    ProbeItemNames();
    GameSettings_SetLanguage(getenv("MART_PT") ? GAME_LANGUAGE_PTBR : GAME_LANGUAGE_EN);
    FlagSet(FLAG_SYS_POKEDEX_GET);
    VarSet(VAR_MAP_SCENE_VIRIDIAN_CITY_MART, 2);
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    SetMoney(&gSaveBlock1Ptr->money, getenv("MART_FUNDS") ? 500 : 1);
    if (getenv("MART_FULL"))
        AddBagItem(ITEM_POKE_BALL, 999);
    if (getenv("MART_SALE"))
        AddBagItem(ITEM_POTION, 1);
    if (getenv("MART_KEY"))
        AddBagItem(ITEM_TOWN_MAP, 1);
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
    if (FuncIsActiveTask(Task_ReturnToItemListAfterItemPurchase)) return 3;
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
            'item_menu.c': [('    BagCreateYesNoMenuTopRight(taskId, &sYesNoMenu_Sell);',
                             '    extern int printf(const char *, ...);\n'
                             '    printf("Sale offer item=%u unit=%u\\n", (unsigned)gSpecialVar_ItemId, (unsigned)ItemId_GetPrice(gSpecialVar_ItemId) / 2);\n'
                             '    BagCreateYesNoMenuTopRight(taskId, &sYesNoMenu_Sell);'),
                            ('        StringExpandPlaceholders(gStringVar4, gText_OhNoICantBuyThat);',
                             '        extern int printf(const char *, ...);\n'
                             '        printf("Sale refused item=%u\\n", (unsigned)gSpecialVar_ItemId);\n'
                             '        StringExpandPlaceholders(gStringVar4, gText_OhNoICantBuyThat);')],
            'main.c': [(marker, BOOT + marker),
                       ('SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);', 'SetMainCallback2(ShopBoot);')],
            'overworld.c': [('    NewGameInitData();\n    ResetInitialPlayerAvatarState();',
                             '    extern void ProbeShopSetup(void);\n    NewGameInitData();\n    ProbeShopSetup();\n    ResetInitialPlayerAvatarState();')],
            'shop.c': [('    BuyMenuConfirmPurchase(taskId, sShopMenuActions_BuyQuit);',
                        '    extern int printf(const char *, ...);\n    printf("Confirm total=%u\\n", (unsigned)sShopData.itemPrice);\n    BuyMenuConfirmPurchase(taskId, sShopMenuActions_BuyQuit);'),
                       ('                BuyMenuDisplayMessage(taskId, gText_YouDontHaveMoney, BuyMenuReturnToItemList);',
                        '                extern int printf(const char *, ...);\n                printf("Rejected item=%u price=%u\\n", (unsigned)itemId, (unsigned)sShopData.itemPrice);\n                BuyMenuDisplayMessage(taskId, gText_YouDontHaveMoney, BuyMenuReturnToItemList);'),
                       ('        BuyMenuDisplayMessage(taskId, gText_NoMoreRoomForThis, BuyMenuReturnToItemList);',
                        '        extern int printf(const char *, ...);\n        printf("Full stack item=%u\\n", (unsigned)tItemId);\n        BuyMenuDisplayMessage(taskId, gText_NoMoreRoomForThis, BuyMenuReturnToItemList);')],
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
        for key in ('MART_PT', 'MART_FUNDS', 'MART_FULL', 'MART_SALE', 'MART_KEY'):
            env.pop(key, None)
        if lang == 'ptbr':
            env['MART_PT'] = '1'
        if name.startswith(('purchase', 'full', 'cancel', 'sale')):
            env['MART_FUNDS'] = '1'
        if name.startswith('sale'):
            env['MART_SALE'] = '1'
        if name.startswith('sale-key'):
            env['MART_KEY'] = '1'
        if name.startswith('full'):
            env['MART_FULL'] = '1'
        proc = subprocess.run([exe], cwd=tmp, env=env, capture_output=True, timeout=90)
        log = (proc.stdout + proc.stderr).decode(errors='replace')
        (exe.parent/f'{name}-{lang}.log').write_text(log, encoding='utf8')
        proc.check_returncode()
        if 'Medicine names checked=13' not in log:
            raise ValueError(f'{name}-{lang}: invalid bilingual medicine names')
        if 'Ball and key names checked=19' not in log:
            raise ValueError(f'{name}-{lang}: invalid bilingual ball or key item names')
        with Image.open(bmp) as image:
            shot = image.convert('RGB')
        if shot.getcolors(15) is not None:
            raise ValueError(f'Empty {name}-{lang}')
        shot.save(exe.parent/f'{name}-{lang}.png')


def verify(base, cancel_only):
    # The real clerk sells a Poké Ball (item 4) for 200. An attempted
    # purchase with 1 must reach the denial branch exactly once.
    # name, page, locked, money, balls
    cases = [('cancel-prompt', 0, 1, 500, 0), ('cancel-list', 2, 1, 500, 0),
             ('cancel-exit', 0, 0, 500, 0)]
    if not cancel_only:
        cases.extend([('refusal', 0, 1, 1, 0), ('list', 2, 1, 1, 0),
                      ('menu', 1, 1, 1, 0), ('exit', 0, 0, 1, 0),
                      ('purchase', 3, 1, 300, 1), ('purchase-exit', 0, 0, 300, 1),
                      ('full', 0, 1, 500, 999), ('full-exit', 0, 0, 500, 999)])
    for name, page, locked, money, balls in cases:
        for lang in ('ptbr', 'en'):
            log = (base/f'{name}-{lang}.log').read_text(encoding='utf8')
            expected = f'Shop page={page} money={money} balls={balls} locked={locked} script=0'
            if (log.count('Rejected item=4 price=200') != int(money == 1)
                    or log.count('Confirm total=200') != int(money != 1)
                    or log.count('Full stack item=4') != int(balls == 999) or expected not in log):
                raise ValueError(f'{name}-{lang}: expected {expected}')
        if not name.endswith('exit'):
            # Compare the dialog itself, ignoring the top money label.
            with Image.open(base/f'{name}-en.png') as en, Image.open(base/f'{name}-ptbr.png') as pt:
                if not ImageChops.difference(en, pt).crop((180, 498, 1080, 662)).getbbox():
                    raise ValueError(f'{name}: expected distinct localized text')
        print('PASS', base.name, name, 'EN/PT-BR', expected)


def verify_sales(base):
    for name, locked, money, potions in [('sale-offer', 1, 500, 1), ('sale-receipt', 1, 650, 0),
                                         ('sale-exit', 0, 650, 0), ('sale-cancel-exit', 0, 500, 1)]:
        for lang in ('ptbr', 'en'):
            log = (base/f'{name}-{lang}.log').read_text(encoding='utf8')
            expected = f'Shop page=0 money={money} balls=0 locked={locked} script=0'
            if (log.count('Sale offer item=13 unit=150') != 1 or expected not in log
                    or f'Potions={potions}' not in log):
                raise ValueError(f'{name}-{lang}: expected {expected} and {potions} Potions')
        if locked:
            with Image.open(base/f'{name}-en.png') as en, Image.open(base/f'{name}-ptbr.png') as pt:
                if not ImageChops.difference(en, pt).crop((180, 498, 1080, 662)).getbbox():
                    raise ValueError(f'{name}: expected distinct localized text')
        print('PASS', base.name, name, 'EN/PT-BR', expected)


def verify_refused_sale(base):
    for name, locked in [('sale-key', 1), ('sale-key-exit', 0)]:
        for lang in ('ptbr', 'en'):
            log = (base/f'{name}-{lang}.log').read_text(encoding='utf8')
            expected = f'Shop page=0 money=500 balls=0 locked={locked} script=0'
            if (log.count('Sale refused item=361') != 1 or 'Sale offer item=' in log
                    or expected not in log or 'Town maps=1' not in log or 'Potions=1' not in log):
                raise ValueError(f'{name}-{lang}: expected Town Map rejection without changing inventory or money')
        print('PASS', base.name, name, 'EN/PT-BR', expected)
    with Image.open(base/'sale-key-en.png') as en, Image.open(base/'sale-key-ptbr.png') as pt:
        if not ImageChops.difference(en, pt).crop((180, 498, 1080, 662)).getbbox():
            raise ValueError('Missing translated key item rejection')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'], required=True)
    parser.add_argument('--prepare', action='store_true')
    subset = parser.add_mutually_exclusive_group()
    subset.add_argument('--cancel-only', action='store_true', help='Test only cancellation at the final Yes/No prompt')
    subset.add_argument('--sale-only', action='store_true', help='Test sale and cancellation with one Potion')
    subset.add_argument('--key-only', action='store_true', help='Test rejection of an unsellable Town Map')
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
        if not args.cancel_only and not args.sale_only:
            # Switch from Items to Key Items, try to sell the Town Map, then leave via B.
            key = [(300, 0x20), (330, 1), (480, 0x80), (515, 1), (710, 0x10), (820, 1)]
            capture(exe, lang, 'sale-key', 970, key)
            capture(exe, lang, 'sale-key-exit', 1690,
                    key + [(1000, 2), (1120, 2), (1400, 2), (1550, 2)])
        if args.key_only:
            continue
        if not args.cancel_only:
            # Choose SELL, offer the only Potion, accept or decline, and return to the field.
            offer = [(300, 0x20), (330, 1), (480, 0x80), (515, 1), (710, 1)]
            sell = offer + [(870, 1)]
            leave = [(1160, 2), (1440, 2), (1580, 2)]
            capture(exe, lang, 'sale-offer', 845, offer)
            capture(exe, lang, 'sale-receipt', 1020, sell)
            capture(exe, lang, 'sale-exit', 1730, sell + [(1050, 2)] + leave)
            capture(exe, lang, 'sale-cancel-exit', 1730, offer + [(870, 2)] + leave)
        if args.sale_only:
            continue
        start = [(300, 0x20), (330, 1), (480, 1), (660, 1)]
        # Accept quantity, decline the final Yes/No prompt with B, then exit.
        prompt = start + [(810, 1)]
        cancel = prompt + [(950, 2)]
        capture(exe, lang, 'cancel-prompt', 930, prompt)
        capture(exe, lang, 'cancel-list', 1030, cancel)
        capture(exe, lang, 'cancel-exit', 1550, cancel + [(1050, 2), (1320, 2), (1450, 2)])
        if args.cancel_only:
            continue
        keys = list(start)
        capture(exe, lang, 'refusal', 780, keys)
        keys.extend([(810, 2)])
        capture(exe, lang, 'list', 890, keys)
        keys.extend([(910, 2)])
        capture(exe, lang, 'menu', 1160, keys)
        keys.extend([(1180, 2), (1300, 2)])
        capture(exe, lang, 'exit', 1430, keys)
        # Accept the default quantity and confirm, then leave through B.
        confirm = prompt + [(950, 1)]
        leave = confirm + [(1100, 2), (1200, 2), (1470, 2), (1600, 2)]
        for case in ('purchase', 'full'):
            capture(exe, lang, case, 1070, confirm)
            capture(exe, lang, case+'-exit', 1740, leave)
    if not args.cancel_only and not args.sale_only:
        verify_refused_sale(base)
    if not args.sale_only and not args.key_only:
        verify(base, args.cancel_only)
    if not args.cancel_only and not args.key_only:
        verify_sales(base)


if __name__ == '__main__':
    main()
