"""Compare local mGBA captures with the same inputs and frame indices."""
import json
from pathlib import Path
from PIL import Image, ImageChops
from gallery_campaign77 import OUT, picture


def pair(title, before, after):
    with Image.open(OUT / (before + '.png')) as left, Image.open(OUT / (after + '.png')) as right:
        assert left.size == right.size == (240, 160)
        a, b = left.convert('RGB'), right.convert('RGB')
        assert all(len(im.getcolors(38400)) >= 12 for im in (a, b))
        if not ImageChops.difference(a, b).getbbox():
            return ''
    return f'<h3>{title}</h3><section>' + picture('Antes', before) + picture('Depois', after) + '</section>'


page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · 84</title><style>
body{margin:3em auto;padding:0 4%;max-width:1040px;background:#101827;color:#f0f5ff;font:17px system-ui}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2%}
figure{margin:0}img{width:100%;height:auto;image-rendering:pixelated;border-radius:6px}
h2,figcaption{color:#65ead2}figcaption{margin-bottom:.5em}h2{margin-top:2em}
</style><h1>Pokémon G World · Etapa 84</h1>
<p>Capturas de cenários isolados no mGBA. Cada par compara o mesmo instante. Quadros idênticos foram omitidos.</p>
<h2>Goldenrod · Recepção da torre</h2>''']
radio = pair('Após a Liga de Hoenn', 'radio83pt/sea-case1-step19', 'radio84pt/sea-case1-step19')
assert radio
page.append(radio)
for name in ('spearow', 'fearow'):
    page.append(f'<h2>{name.title()}</h2>')
    old, new = [OUT / folder / name for folder in ('f84pre', 'f84post')]
    assert json.loads((old / 'motion.json').read_text()) != json.loads((new / 'motion.json').read_text())
    frames = [pair(f'Curva · quadro {i}', f'f84pre/{name}/corner-case1-step{i}',
                   f'f84post/{name}/corner-case1-step{i}') for i in range(0, 16, 2)]
    assert any(frames)
    page.extend(frames)
html = ''.join(page) + '</html>'
(OUT / 'galeria84.html').write_text(html, encoding='utf8')
print(html.count('<img'), 'captures')
