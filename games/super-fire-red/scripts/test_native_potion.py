"""Native, disposable Potion selection and refusal at full HP in both languages."""
import argparse
import json
from PIL import Image, ImageChops

from test_native_wild import BOOT, GAME, capture
from test_native_dex import digest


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
            boot = '#include "item.h"\n#include "constants/items.h"\n' + BOOT.replace(
                '    CalculatePlayerPartyCount();',
                '    CalculatePlayerPartyCount();\n    AddBagItem(ITEM_POTION, 2);')
            if language == 'en':
                boot = boot.replace('GAME_LANGUAGE_PTBR', 'GAME_LANGUAGE_EN')
            prepare(args.platform, exe, game, boot, 'WildBoot')
            continue
        game = GAME / 'output/pc' / args.platform / ('pokemon-g-world' + suffix)
        if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
            raise ValueError('Probe or game changed')
        keys = [(1500, 0x10), (1520, 1)]
        capture(exe, 1700, 'bag', keys)
        keys.extend([(1720, 1), (1800, 1), (1960, 1)])
        capture(exe, 2100, 'refusal', keys)


    if not args.prepare:
        for name in ('bag', 'refusal'):
            with Image.open(base/'en'/(name+'.png')) as en, Image.open(base/'ptbr'/(name+'.png')) as pt:
                # The explanatory message occupies the bottom text area.
                bounds = (175, 500, 1050, 658)
                if not ImageChops.difference(en.convert('RGB'), pt.convert('RGB')).crop(bounds).getbbox():
                    raise ValueError(f'{name} lacks distinct localized messages')
        print('PASS bilingual Potion screens', args.platform)


if __name__ == '__main__':
    main()
