"""Generate the offline bilingual review from clean stage 138 captures."""
import argparse
from html import escape
from pathlib import Path

from PIL import Image, ImageChops
from gallery_revision126 import GAME, picture

HEADER = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 138</title><style>
body{background:#091420;color:#e7f3ff;font:16px/1.5 system-ui;max-width:1180px;margin:auto;padding:3vw}
nav{display:flex;gap:1em;flex-wrap:wrap;background:#091420;padding:12px 0;position:sticky;top:0}
a,figcaption{color:#72e5c8}h2{margin-top:2em;scroll-margin-top:6em}
section{display:grid;grid-template-columns:1fr 1fr;gap:14px}
figure,details{background:#15283b;margin:6px 0;padding:12px;border-radius:10px}
img{width:100%;image-rendering:pixelated;display:block;margin-top:10px}
summary{cursor:pointer}summary:focus-visible,a:focus-visible{outline:3px solid #fac766}
@media(max-width:700px){section{grid-template-columns:1fr}nav{position:static}}</style>
<h1>G World · Revisão 138</h1><nav><a href="#diff">Antes e depois</a>
<a href="#bolsa">Bolsa</a><a href="#loja">Itens</a><a href="#pc">Diálogos</a><a href="#gba">GBA</a></nav>
<p>Capturas de testes com comandos programados. Abra cada seção para acompanhar a conversa.</p>
<h2 id="diff">Antes e depois · Windows</h2>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    root = GAME/'output'
    hints = root/'native-hints/build138/windows'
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
    bag = root/'native-field-bag/windows'
    act = root/'native-bag-action/windows'
    mart = root/'native-mart/windows'
    old = folder/'before'
    guide = folder/'choices'
    parts.append('<p>Os nomes de itens e golpes permanecem em inglês. A interface e as descrições acompanham o idioma.</p>')
    for name,after in [('balls',bag/'ptbr'),('action',act/'ptbr'),('off',act/'ptbr'),('sale-key-ptbr',mart)]:
        file = name+'.png'
        pair(old/file,after/file,'Antes · 137','Depois · 138')
    pair(old/'action138.png',act/'ptbr/action.png','Antes · comando cortado','Depois · ATALHO')
    for key in ('guide2','guide3'):
        pair(old/(key+'.png'),guide/f'choices-111-{key}.png','Antes · guia','Depois · 138d')
    parts.append('<h2 id="bolsa">Bolsa · Windows</h2>')
    for key in ('action','cancelled','off','on','back'):
        pair(act/'ptbr'/(key+'.png'),act/'en'/(key+'.png'))
    parts.append('<h2 id="loja">Venda e itens-chave</h2>')
    for key in ('sale-key','sale-offer','sale-receipt','sale-cancel-exit'):
        pair(mart/(key+'-ptbr.png'),mart/(key+'-en.png'))
    parts.append('<h2 id="pc">Itens nas conversas</h2>')
    for pt in sorted(hints.glob('*-ptbr*.png')):
        en = hints/pt.name.replace('-ptbr','-en')
        if en.exists():
            pair(pt,en)
        else:
            parts.append(show(pt,'PT-BR · continuação'))
    parts.append('<h2 id="gba">Golpes · mGBA</h2>')
    for suite in ('categories-ui','categories-ui-expanded'):
        for i in range(5):
            pair(folder/suite/f'ptbr-category-{i}.png',folder/suite/f'en-category-{i}.png')
    parts.append('<h2>Novo jogo · normal, Hardcore e Randomizer</h2>')
    for mode in ('00','01','10','11'):
        title = ('Normal','Hardcore')[int(mode[0])] + (' · fixo',' · Randomizer')[int(mode[1])]
        parts.append('<details><summary>'+title+'</summary>')
        for stage in ('mode','review','randomizer','guide1','guide2','back','guide3'):
            pair(guide/f'choices-1{mode}-{stage}.png',guide/f'choices-0{mode}-{stage}.png')
        for platform in ('windows','linux'):
            shots = root/'native-choices'/platform
            pair(shots/f'1{mode}.png',shots/f'0{mode}.png',platform+' · PT-BR',platform+' · EN')
        parts.append('</details>')
    html = '\n'.join(parts)+'</html>'
    (folder/'galeria.html').write_text(html, encoding='utf8')
    print(len(files), 'pares', html.count('<img '), 'imagens')


if __name__ == '__main__':
    main()
