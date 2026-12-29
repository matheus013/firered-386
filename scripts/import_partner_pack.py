"""Convert a user-supplied Merrp graphics directory into a local G World pack."""
import argparse
import re
from pathlib import Path
from PIL import Image

GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'


def pack_frame(frame):
    pixels = frame.tobytes()
    if not any(pixels) or max(pixels) > 15:
        raise ValueError("Expected nonempty 4bpp frame")
    return bytes(pixels[i] | pixels[i+1] << 4
                 for y in range(0, 32, 8) for x in range(0, 32, 8)
                 for row in range(y, y+8) for i in range(row*32+x, row*32+x+8, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graphics', type=Path)
    parser.add_argument('--output', type=Path, default=GAME/'output/partners.4bpp')
    args = parser.parse_args()
    definitions = (GAME/'include/constants/species.h').read_text()
    entries = {int(n): name.lower() for name,n in re.findall(
        r'^#define SPECIES_(\w+)\s+(\d+)', definitions, re.M)
        if 1 <= int(n) <= 411 and not 252 <= int(n) <= 276}
    if len(entries) != 386:
        raise ValueError('Expected all 386 species')
    entries[201] = 'unown_a'
    for index, suffix in enumerate([*'bcdefghijklmnopqrstuvwxyz','exclamation','question'],413):
        entries[index] = 'unown_' + suffix
    result = bytearray(440*3072)
    duplicates = []
    for species, name in entries.items():
        path = args.graphics/'object_events/pics/pokemon'/f'{name}.png'
        with Image.open(path) as sheet:
            if sheet.size != (192,32) or sheet.mode != 'P':
                raise ValueError(f'Invalid sheet {path}')
            frames = [pack_frame(sheet.crop((x,0,x+32,32))) for x in range(0,192,32)]
        if len(set(frames[::2])) < 3:
            duplicates.append(name)
        result[species*3072:(species+1)*3072] = b''.join(frames)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(result)
    print(len(entries), 'sheets,', len(entries)*6, 'frames. Repeated standing poses:', duplicates)


if __name__ == '__main__':
    main()
