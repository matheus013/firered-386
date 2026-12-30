"""Generate the offline bilingual review from clean stage 137 captures."""
import argparse
from html import escape
from pathlib import Path

from PIL import Image, ImageChops
from gallery_revision126 import GAME, picture

HEADER = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 137</title><style>
body{background:#091420;color:#e7f3ff;font:16px/1.5 system-ui;max-width:1180px;margin:auto;padding:3vw}
nav{display:flex;gap:1em;flex-wrap:wrap;background:#091420;padding:12px 0;position:sticky;top:0}
a,figcaption{color:#72e5c8}h2{margin-top:2em;scroll-margin-top:6em}
section{display:grid;grid-template-columns:1fr 1fr;gap:14px}
figure,details{background:#15283b;margin:6px 0;padding:12px;border-radius:10px}
img{width:100%;image-rendering:pixelated;display:block;margin-top:10px}
summary{cursor:pointer}summary:focus-visible,a:focus-visible{outline:3px solid #fac766}
@media(max-width:700px){section{grid-template-columns:1fr}nav{position:static}}</style>
<h1>G World · Revisão 137</h1><nav><a href="#diff">Antes e depois</a>
<a href="#bolsa">Bolsa</a><a href="#loja">Loja</a><a href="#pc">Diálogos</a><a href="#gba">GBA</a></nav>
<p>Capturas de testes com comandos programados. Abra cada seção para acompanhar a conversa.</p>
<h2 id="diff">Antes e depois · Windows</h2>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    root = GAME/'output'
    hints = root/'native-hints/build137/windows'
    parts = [HEADER]

    def show(path, caption):
        with Image.open(path) as frame:
            if frame.size not in ((1280,720),(240,160)) or frame.convert('RGB').getcolors(4):
                raise ValueError(path)
        return picture(path, caption)

    def pair(a, b, left='PT-BR', right='EN'):
        parts.append('<section>'+show(a,left)+show(b,right)+'</section>')

    files = {p.name for p in hints.glob('*.png')}
    linux = hints.parent/'linux'
    if files != {p.name for p in linux.glob('*.png')}:
        raise ValueError('Conjuntos Windows e Linux diferentes')
    for name in files:
        with Image.open(hints/name) as a, Image.open(linux/name) as b:
            if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(name)
    final = root/'native-hints/build137b/windows'
    action = root/'native-bag-action/windows'
    old = root/'native-bag-action-before/windows/ptbr'
    bag = root/'native-field-bag/windows'
    mart = root/'native-mart/windows'
    parts.append('<p>Aviso de experiência após 210 quadros de espera.</p>')
    for name in ['action.png','off.png']:
        pair(old/name,action/'ptbr'/name,'Antes · 136','Depois · 137')
    for name in ['key-items.png','balls.png']:
        pair(folder/'before'/name,bag/'ptbr'/name,'Antes · 136','Depois · 137')
    for name in ['rail-visit-ptbr.png','aqua-cabin-ptbr.png','sale-key-ptbr.png']:
        current = mart if name.startswith('sale') else final
        with Image.open(folder/'before'/name) as a, Image.open(current/name) as b:
            if not ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError('Sem alteração em '+name)
        pair(folder/'before'/name,current/name,'Antes · 137','Depois · 137b')
        for extra in current.glob(name[:-4]+'-page*.png'):
            parts.append(show(extra,'Continuação · 137b'))
    parts.append('<h2 id="bolsa">EXP. EQUIPE · menu, cancelamento e uso</h2>')
    for key in ['action','cancelled','off','on','back']:
        pair(action/'ptbr'/(key+'.png'),action/'en'/(key+'.png'))
    parts.append('<h2 id="loja">Recusa de venda e retorno ao campo</h2>')
    for key in ['sale-key','sale-key-exit']:
        pair(mart/(key+'-ptbr.png'),mart/(key+'-en.png'))
    parts.append('<h2 id="pc">Transporte e missões · Windows</h2>')
    for pt in sorted(hints.glob('*-ptbr.png')):
        key = pt.name[:-9]
        source = final if key in ('rail-visit','aqua-cabin') else hints
        parts.append('<details><summary>'+escape(key)+'</summary>')
        pair(source/f'{key}-ptbr.png',source/f'{key}-en.png')
        for lang in ('ptbr','en'):
            for extra in sorted(source.glob(f'{key}-{lang}-*.png')):
                parts.append(show(extra,extra.stem))
        parts.append('</details>')
    parts.append('<h2 id="gba">GBA · mGBA em 240 × 160 · revisão 137</h2>')
    for i in range(1,20):
        name = f'sea-case{i}-step20.png'
        parts.append(f'<details><summary>Cenário {i}</summary>')
        pair(folder/'story-pt'/name,folder/'story-en'/name)
        parts.append('</details>')
    html = '\n'.join(parts)+'</html>'
    (folder/'galeria.html').write_text(html, encoding='utf8')
    print(len(files), 'pares', html.count('<img '), 'imagens')


if __name__ == '__main__':
    main()
