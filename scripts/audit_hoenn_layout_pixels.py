"""Compare every imported exterior cell with its Emerald source, including tile pixels.

This static audit complements emulator tests; it does not validate animation or events.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import struct

from PIL import Image
from convert_hoenn_graphics import palette, rendered_entry


def words(path):
    return [value for (value,) in struct.iter_unpack('<H', path.read_bytes())]


def renderer(primary, secondary, split):
    sheets = [Image.open(folder / 'tiles.png') for folder in (primary, secondary)]
    tables = [words(folder / 'metatiles.bin') for folder in (primary, secondary)]
    palettes = {i: palette((primary if i < 6 else secondary) / f'palettes/{i:02}.pal')
                for i in range(13)}

    @lru_cache(None)
    def tile(index):
        table, local = (tables[0], index) if index < split else (tables[1], index - split)
        entries = table[local * 8:local * 8 + 8]
        if len(entries) != 8:
            raise ValueError(f'Metatile {index:#x} outside table')
        result = [None] * 256
        for quadrant, entry in enumerate(entries):
            x0, y0 = (quadrant % 2) * 8, (quadrant % 4 // 2) * 8
            for pos, color in enumerate(rendered_entry(entry, *sheets, split, palettes)):
                if color is not None:
                    result[(y0 + pos // 8) * 16 + x0 + pos % 8] = color
        return tuple(result)
    return tile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--map', required=True)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_]+', args.map):
        parser.error('Invalid map name')
    layouts = []
    for root, name in ((args.source, args.map), (args.game, 'Hoenn_' + args.map)):
        header = json.loads((root / f'data/maps/{name}/map.json').read_text())
        layouts.append(next(l for l in json.loads((root / 'data/layouts/layouts.json').read_text())['layouts']
                            if l.get('id') == header['layout']))
    source, target = layouts
    assert (source['width'], source['height']) == (target['width'], target['height'])
    # Resolve the actual installed atlas, rather than trusting the conversion report.
    headers = (args.game / 'src/data/tilesets/headers.h').read_text()
    graphics = (args.game / 'src/data/tilesets/graphics.h').read_text()
    folders = []
    for key in ('primary_tileset', 'secondary_tileset'):
        body = re.search(r'const struct Tileset ' + target[key] + r' =\s*\{(.*?)\};', headers, re.S)[1]
        symbol = re.search(r'\.tiles = (\w+)', body)[1]
        path = re.search(symbol + r'\[\] = INCBIN_U32\("([^"]+)"\)', graphics)[1]
        folders.append((args.game / path).parent)
    secondary = re.sub(r'(?<!^)(?=[A-Z])', '_', source['secondary_tileset'].removeprefix('gTileset_')).lower()
    original = renderer(args.source / 'data/tilesets/primary/general',
                        args.source / 'data/tilesets/secondary' / secondary, 512)
    installed = renderer(*folders, 640)
    blocks = [words(root / layout['blockdata_filepath'])
              for root, layout in ((args.source, source), (args.game, target))]
    assert len(blocks[0]) == len(blocks[1]) == target['width'] * target['height']
    preview = Image.new('RGB', (target['width'] * 16, target['height'] * 16))
    for cell, (before, after) in enumerate(zip(*blocks)):
        assert before & 0xFC00 == after & 0xFC00, (cell, 'collision/elevation changed')
        expected, actual = original(before & 1023), installed(after & 1023)
        assert expected == actual, (cell, 'static pixels differ from Emerald')
        tile = Image.new('RGB', (16, 16))
        tile.putdata([color or (0, 0, 0) for color in actual])
        preview.paste(tile, (cell % target['width'] * 16, cell // target['width'] * 16))
    report = {'map': args.map, 'cells': len(blocks[0]), 'pixels': len(blocks[0]) * 256,
              'status': 'passed', 'scope': 'static pixels and collision/elevation; excludes sprites, animation, scripts',
              'target_layout_sha256': hashlib.sha256((args.game / target['blockdata_filepath']).read_bytes()).hexdigest()}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        preview.save(args.preview)
    print(json.dumps(report))


if __name__ == '__main__':
    main()
