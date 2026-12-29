"""Native Potion healing, inventory accounting and full-HP refusal in both languages."""
import argparse
import json
import os
import re
from unittest.mock import patch
from PIL import Image, ImageChops

from test_native_wild import BOOT, GAME, capture
from test_native_dex import digest

OBSERVE = r"""
#include "item.h"
#include "constants/items.h"
extern int atexit(void (*function)(void));
extern int printf(const char *format, ...);
static void PotionState(void)
{
    printf("Potion state hp=%u max=%u stock=%u\n",
           (unsigned)GetMonData(&gPlayerParty[0], MON_DATA_HP),
           (unsigned)GetMonData(&gPlayerParty[0], MON_DATA_MAX_HP),
           (unsigned)BagGetQuantityByItemId(ITEM_POTION));
}
"""
SETUP = r"""
    CalculatePlayerPartyCount();
    AddBagItem(ITEM_POTION, 2);
    if (getenv("POTION_DAMAGE"))
    {
        u16 hp = GetMonData(&gPlayerParty[0], MON_DATA_MAX_HP) - 30;
        SetMonData(&gPlayerParty[0], MON_DATA_HP, &hp);
    }
    PotionState();
    atexit(PotionState);
"""


def verify_state(folder, name):
    log = (folder / (name + '.log')).read_bytes()
    states = [tuple(map(int, match)) for match in re.findall(
        rb'Potion state hp=(\d+) max=(\d+) stock=(\d+)', log)]
    expected = [(140, 170, 2), (160, 170, 1)] if name == 'healing' else [(170, 170, 2)] * 2
    if states != expected:
        raise ValueError(f'{folder.name} {name} HP, maximum HP and stock: {states}, expected {expected}')
    print('PASS', folder.name, name, states)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux','windows'], required=True)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    suffix = '.exe' if args.platform == 'windows' else ''
    base = GAME / 'output/native-potion' / args.platform
    for language in ('ptbr', 'en'):
        folder = base / language
        folder.mkdir(parents=True, exist_ok=True)
        exe = folder / ('potion-probe' + suffix)
        if args.prepare:
            from test_native_dex import CACHE, prepare
            game = CACHE / ('native-' + args.platform) / ('pokemon-g-world' + suffix)
            boot = BOOT.replace('static void WildIdle', OBSERVE + 'static void WildIdle')
            boot = boot.replace('    CalculatePlayerPartyCount();', SETUP)
            if language == 'en':
                boot = boot.replace('GAME_LANGUAGE_PTBR', 'GAME_LANGUAGE_EN')
            prepare(args.platform, exe, game, boot, 'WildBoot')
            continue
        game = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
        if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
            raise ValueError('Probe or game changed')
        keys = [(1500, 0x10), (1520, 1)]
        with patch.dict(os.environ):
            os.environ.pop('POTION_DAMAGE', None)
            capture(exe, 1700, 'bag', keys)
            keys.extend([(1720, 1), (1800, 1), (1960, 1)])
            capture(exe, 2100, 'refusal', keys)
            os.environ['POTION_DAMAGE'] = '30'
            capture(exe, 2100, 'healing', keys)

    if not args.prepare:
        for name in ('bag', 'refusal', 'healing'):
            for language in ('ptbr', 'en'):
                verify_state(base / language, name)
            with Image.open(base/'en'/(name+'.png')) as en, Image.open(base/'ptbr'/(name+'.png')) as pt:
                # The explanatory message occupies the bottom text area.
                bounds = (175, 500, 1050, 658)
                if not ImageChops.difference(en.convert('RGB'), pt.convert('RGB')).crop(bounds).getbbox():
                    raise ValueError(f'{name} lacks distinct localized messages')
        print('PASS bilingual Potion screens', args.platform)


if __name__ == '__main__':
    main()
