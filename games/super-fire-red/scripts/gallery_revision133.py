"""Build an offline before/after report for the stage 133 desktop captures."""
import argparse
from html import escape
from pathlib import Path

from PIL import Image, ImageChops
from gallery_revision126 import GAME, picture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    before = args.folder / 'before'
    root = GAME/'output'
    hints = root/'native-hints/windows'
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 133</title><style>
body{font:17px/1.5 system-ui;color:#edf6fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px;image-rendering:pixelated}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Revisão 133</h1>
<p>Capturas do PC nativo em Windows. Use os links para comparar os estados.</p>
<a href="#nome">Nome</a> · <a href="#loja">Loja</a> · <a href="#opcoes">Opções</a> · <a href="#historia">Missões</a>
<h2 id="nome">Antes e depois · segure A para alternar os acentos</h2>"""]

    def pair(a,b,left,right):
        for file in (a,b):
            with Image.open(file) as im:
                if im.size != (1280,720) or im.convert('RGB').getcolors(4) is not None:
                    raise ValueError(file)
        parts.append('<section>'+picture(a,left)+picture(b,right)+'</section>')

    ui = root/'native-encounters/windows'
    mart = root/'native-mart/windows'
    opts = root/'native-options/windows'
    base = 'ui-name-ptbr-base.png'
    pair(before/base,ui/base,'Antes · revisão 132','Depois · revisão 133')
    pair(ui/'name-ptbr-acute.png',ui/'name-ptbr-full.png','Á após segurar A','Ã na última posição')
    parts.append('<h2 id="loja">Viridian · compra recusada e retorno</h2>')
    for key,title in [('refusal','Dinheiro insuficiente'),('list','Voltar à lista'),('menu','Menu da loja'),('exit','Saída')]:
        pair(mart/f'{key}-ptbr.png',mart/f'{key}-en.png',title+' · PT-BR',title+' · EN')
    parts.append('<h2 id="opcoes">Opções · navegação pelo direcional</h2>')
    for key,title in [('menu','Menu'),('text','Texto'),('last','Voltar'),('language','Idioma'),('speed','Velocidade'),('back','Retorno')]:
        pair(opts/'ptbr'/f'{key}.png',opts/'en'/f'{key}.png',title+' · PT-BR',title+' · EN')
    parts.append('<h2 id="historia">Missões · diálogos e recompensas</h2>')
    for key,title in [('full','Doces'),('balls-full','Dive Balls')]:
        pair(hints/f'{key}-ptbr.png',hints/f'{key}-ptbr-again.png',title+' · sem espaço',title+' · espaço liberado no teste')
    for pt in sorted(hints.glob('*-ptbr.png')):
        key = pt.name[:-9]
        parts.append('<details><summary>'+escape(key)+'</summary>')
        pair(pt,hints/f'{key}-en.png','PT-BR','EN')
        for lang in ('ptbr','en'):
            for frame in sorted(hints.glob(f'{key}-{lang}-*.png')):
                parts.append(picture(frame,frame.stem))
        parts.append('</details>')
    for path in hints.glob('*.png'):
        with Image.open(path) as a, Image.open(hints.parent/'linux'/path.name) as b:
            if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(path.name)
    page = '\n'.join(parts)+'</html>'
    print(page.count('<img '), 'images')
    (args.folder/'galeria.html').write_text(page,encoding='utf8')


if __name__ == '__main__':
    main()
