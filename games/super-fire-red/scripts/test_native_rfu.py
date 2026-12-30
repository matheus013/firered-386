"""Audit RFU gates, then exercise Mystery Gift on disposable native saves."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from PIL import Image
from test_native_cancel_save import GAME, TITLE, run

# Reviewed RGB crops at default 4x nearest-neighbour scaling, no user-specific text.
GOLDEN = {
    'en': {'focus': '6186e1bfa049042f24d899f258a5aedf2a02425cceec28402604d0b2100bb316',
           'error': 'c7cc57a401bdedb2d27112d71cffa342e4285f01f866be30992e8cf414c0c117'},
    'ptbr': {'focus': 'a75f38e549ea75e83320fe215c270d691155df79259c40b5b4757e6459cc9061',
             'error': '27acb24de9ef145885109ac3bd15faef343318a28cb5a4d1d1b966a983712e83'},
}
TITLE_RETURN = '31e326818323d638b0008ec239b318cbac9f889f1fc48f14338d44fb46b2d91b'


def audit():
    def ordered(file, *parts):
        source = (GAME / file).read_text(encoding='utf8')
        for part in parts:
            if part not in source:
                raise ValueError(f'{file} missing {part}')
            source = source.split(part, 1)[1]

    ordered('src/link.c', 'bool8 IsWirelessAdapterConnected(void)',
            'rfu_LMAN_REQBN_softReset_and_checkID() == RFU_ID', 'return TRUE;', 'return FALSE;')
    ordered('native/port.patch', 'bool8 IsWirelessAdapterConnected(void)', '+#ifdef PORTABLE',
            '+    SetWirelessCommType0_Internal();', '+    return FALSE;', '+#else')
    ordered('data/scripts/cable_club.inc', 'CableClub_EventScript_UnionRoomAttendant::',
            'FLAG_SYS_POKEDEX_GET', 'IsBadEggInParty', 'IsWirelessAdapterConnected',
            'goto_if_eq VAR_RESULT, FALSE, CableClub_EventScript_UnionRoomAdapterNotConnected',
            'case SCR_MENU_CANCEL, CableClub_EventScript_AbortLink', 'call EventScript_AskSaveGame',
            'warpspinenter MAP_UNION_ROOM', 'special RunUnionRoom',
            'CableClub_EventScript_UnionRoomAdapterNotConnected::',
            'msgbox CableClub_Text_UnionRoomAdapterNotConnected', 'release', 'return')
    ordered('src/main_menu.c', 'IsMysteryGiftEnabled() == TRUE', 'tMGErrorType = 1;',
            'if (!IsWirelessAdapterConnected())', 'func = Task_MysteryGiftError;',
            'SetMainCallback2(CB2_InitMysteryGift)', 'PrintMessageOnWindow4(gText_WirelessNotConnected)',
            'JOY_NEW(A_BUTTON | B_BUTTON)', 'func = Task_ReturnToTileScreen')
    print('PASS static RFU gates for GBA and PC', flush=True)


def fixture(source):
    data = bytearray(source.read_bytes())
    if len(data) != 131072:
        raise ValueError('Expected a 128 KiB save')
    # FLAG_SYS_MYSTERY_GIFT_ENABLED at SaveBlock1.flags + 0x839//8, section 2.
    for i in range(0, 28*4096, 4096):
        if struct.unpack_from('<H', data, i+0xff4)[0] == 2:
            data[i + 0xee0 + 0x839//8 - 0xf80] |= 1 << (0x839 % 8)
            total = sum(struct.unpack_from('<992I', data, i)) & 0xffffffff
            struct.pack_into('<H', data, i+0xff6, (total + (total >> 16)) & 65535)
    return data


def exercise(platform, lang, source):
    exe = GAME/'output/pc'/platform/('pokemon-g-world.exe' if platform == 'windows' else 'pokemon-g-world')
    out = GAME/'output/native-rfu'/platform/lang
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        save = tmp/'firered-386.sav'
        data = fixture(source)
        save.write_bytes(data)
        keys = TITLE + [(450, 1), (870, 128), (930, 128)]
        error = keys + [(1000, 1)]
        for label, trace, frames in [('focus', keys, 980), ('error', error, 1250),
                                     ('back', error + [(1270, 2)], 1500)]:
            run(exe, out, tmp, trace, frames, label)
            if save.read_bytes() != data:
                raise ValueError(f'Save changed after {label}')
            box = (160, 40, 1120, 680) if label == 'back' else (255, 510, 1040, 656)
            expected = TITLE_RETURN if label == 'back' else GOLDEN[lang][label]
            with Image.open(out/(label+'.png')) as image:
                if sha256(image.convert('RGB').crop(box).tobytes()).hexdigest() != expected:
                    raise ValueError(f'Unexpected {platform} {lang} {label}')
            print('PASS', platform, lang, label, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=('windows', 'linux'), required=True)
    parser.add_argument('--en', type=Path, required=True)
    parser.add_argument('--ptbr', type=Path, required=True)
    args = parser.parse_args()
    audit()
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda lang: exercise(args.platform, lang, getattr(args, lang)), GOLDEN))
