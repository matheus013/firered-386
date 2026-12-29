"""Convert a user-supplied Merrp graphics directory into a local G World pack."""
import argparse
import re
import struct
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


SLOT = 3072 + 64 + 4
CASTFORM_WEATHER = ('sunny', 'rainy', 'snowy')


def palette_bytes(graphics, name, sheet):
    species = 'unown' if name.startswith('unown_') else name
    folder = graphics/'pokemon'/species
    if species == 'castform' or species.startswith('castform_'):
        folder = graphics/'pokemon'/'castform'/(species.partition('_')[2] or 'normal')
    used = set(sheet.tobytes()) - {0}
    colors = []
    for variant in ('normal', 'shiny'):
        pal = (folder/f'{variant}.pal').read_text().splitlines()
        if pal[:3] != ['JASC-PAL', '0100', '16'] or len(pal[3:]) != 16:
            raise ValueError(f'Invalid palette: {folder}/{variant}')
        for index, line in enumerate(pal[3:]):
            r,g,b = map(int, line.split())
            value = (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)
            if index in used and value == 0x7c1f:
                # Unused battle slots can be painted on the walking sheet.
                # Dratini's index 5 is blank in both palettes, use its outline.
                if species == 'dratini' and index == 5:
                    value = 0x0842
                elif variant == 'shiny':
                    value = colors[index]
                else:
                    raise ValueError(f'Unmapped color {name} {index}')
            colors.append(value)
    return struct.pack('<32H', *colors)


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
    # Weather forms are sheet IDs only, after the last Unown. Never reuse
    # the old Unown species IDs (252..276) for unrelated forms.
    for index, suffix in enumerate(CASTFORM_WEATHER, 440):
        entries[index] = 'castform_' + suffix
    result = bytearray((max(entries) + 1)*SLOT)
    duplicates = []
    for species, name in entries.items():
        path = args.graphics/'object_events/pics/pokemon'/f'{name}.png'
        with Image.open(path) as sheet:
            if sheet.size != (192,32) or sheet.mode != 'P':
                raise ValueError(f'Invalid sheet {path}')
            poses = [sheet.crop((x,0,x+32,32)) for x in range(0,192,32)]
            frames = [pack_frame(pose) for pose in poses]
            palettes = palette_bytes(args.graphics, name, sheet)
            # North poses face the trainer. Use both strides to avoid bobbing.
            clearance = max(0, 9 - min(pose.getbbox()[1] for pose in poses[2:4]))
        if len(set(frames[::2])) < 3:
            duplicates.append(name)
        result[species*SLOT:(species+1)*SLOT] = b''.join(frames) + palettes + bytes([clearance,0,0,0])
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(result)
    print(len(entries), 'sheets,', len(entries)*6, 'frames. Repeated standing poses:', duplicates)


if __name__ == '__main__':
    main()
