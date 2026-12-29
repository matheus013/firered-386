"""Produce matched mGBA views of the expansion, using two disposable builds."""
from pathlib import Path
import argparse
import base64
from PIL import Image
from test_victory_road import run_paths
import test_dewford_journey as driver

VIEWS = [
    ('Laboratório de Alph', 'JOHTO_RUINS_OF_ALPH_LAB', 4, 6),
    ('Primeira inscrição', 'JOHTO_RUINS_OF_ALPH_WORDS_ROOM1', 12, 6),
    ('Cliff Edge Cave', 'JOHTO_CLIFF_EDGE_CAVE', 10, 10),
    ('Scorched Slab', 'HOENN_SCORCHED_SLAB', 7, 6),
    ('Liga de Hoenn', 'HOENN_EVER_GRANDE_CITY_HALL1', 5, 10),
    ('Dragon’s Den', 'JOHTO_DRAGONS_DEN_CAVERN', 31, 47),
]


def capture(build):
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        raise ValueError('Provide a disposable GBA build with DEWFORD_ACTIVE unset')
    out = build/'interior-gallery'
    out.mkdir(exist_ok=False)
    run_paths(build, out, [[('MAP_' + name, x, y)] for _, name, x, y in VIEWS])


def render(before, after, output):
    html = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Exploração</title><style>
body{background:#0c1622;color:#eeffff;font:16px system-ui;margin:3% auto;padding:0 3%;max-width:1040px}
h2{color:#79e6cf}section{display:grid;grid-template-columns:1fr 1fr;gap:16px}
img{display:block;width:100%;image-rendering:pixelated;margin-top:8px;border-radius:6px}
@media(max-width:580px){section{grid-template-columns:1fr}}</style>
<h1>G World · Cavernas e interiores</h1>
<p>Capturas do mGBA em posições preparadas. Mesmas coordenadas nas duas versões.</p>''']
    for i, (title, _, x, y) in enumerate(VIEWS, 1):
        html.append(f'<h2>{title} · {x}, {y}</h2><section>')
        pair = []
        for label, folder in [('Antes · 55012d46', before), ('Depois', after)]:
            path = folder/f'sea-case{i}-step0.png'
            with Image.open(path) as im:
                if im.convert('RGB').getcolors(10) is not None:
                    raise ValueError(f'Insufficient colors in {path}')
                pair.append(im.convert('RGB').tobytes())
            data = base64.b64encode(path.read_bytes()).decode()
            html.append(f'<div>{label}<img alt="{title} · {label}" src="data:image/png;base64,{data}"></div>')
        if pair[0] == pair[1]:
            raise ValueError(f'Unchanged frame in {title}')
        html.append('</section>')
    output.write_text('\n'.join(html) + '</html>', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--capture', type=Path)
    mode.add_argument('--render', type=Path, nargs=3, metavar=('BEFORE', 'AFTER', 'HTML'))
    args = parser.parse_args()
    if args.capture:
        capture(args.capture.resolve())
    else:
        render(*args.render)
