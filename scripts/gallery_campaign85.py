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
<title>G World Â· 84</title><style>
body{margin:3em auto;padding:0 4%;max-width:1040px;background:#101827;color:#f0f5ff;font:17px system-ui}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2%}
figure{margin:0}img{width:100%;height:auto;image-rendering:pixelated;border-radius:6px}
h2,figcaption{color:#65ead2}figcaption{margin-bottom:.5em}h2{margin-top:2em}
</style><h1>PokÃ©mon G World Â· Etapa 85</h1>
<p>Capturas de cenÃ¡rios isolados no mGBA. Cada par compara o mesmo instante. Quadros idÃªnticos foram omitidos.</p>
<h2>Goldenrod Â· RecepÃ§Ã£o da torre</h2>''']
names = ('spearow', 'fearow', 'pidgey', 'pidgeotto', 'pidgeot')
links = ' '.join(f'<a style="color:#65ead2" href="#{n}">{n.title()}</a>' for n in names)
page[0] = page[0].replace('</nav>', links + '</nav>')
for name in names:
    page.append(f'<h2 id="{name}">{name.title()}</h2>')
    before, after = [json.loads((OUT / folder / name / 'motion.json').read_text())
                     for folder in ('field85pre', 'field85post')]
    assert before['0'] == after['0']
    assert before.keys() == after.keys()
    for i in range(1, 16):
        old, new = before[str(i)], after[str(i)]
        assert new[2:] == old[2:] and new[1] > old[1]
        assert abs(new[0]) >= 15 or new[1] >= 22, (name, i, new)
    for i in (6, 14, 12, 10, 8, 4, 2):
        frame = f'{name}/corner-case1-step{i}'
        result = pair(f'Curva · quadro {i}', 'field85pre/' + frame, 'field85post/' + frame)
        assert result, frame
        page.append(result)
html = ''.join(page) + '</html>'
(OUT / 'galeria85.html').write_text(html, encoding='utf8')
print(html.count('<img'), 'captures')
