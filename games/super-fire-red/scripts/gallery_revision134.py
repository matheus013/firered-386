"""Build an offline before/after report for the stage 134 desktop captures."""
import argparse
from html import escape
from pathlib import Path

from PIL import Image, ImageChops
from test_native_dex import digest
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
<title>G World · Revisão 134</title><style>
body{font:17px/1.5 system-ui;color:#edf6fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px;image-rendering:pixelated}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Revisão 134</h1>
<p>Capturas do PC nativo em Windows. Use os links para comparar os estados.</p>
<a href="#revisao">Revisão</a> · <a href="#nome">Nomes</a> · <a href="#loja">Compras</a> · <a href="#opcoes">Idioma</a> · <a href="#historia">Missões</a>
<h2 id="revisao">Diálogos em contexto</h2>
<p>Antes e depois mostram o mesmo ponto da conversa. Abra as missões no fim da página para acompanhar as próximas falas.</p>"""]

    def pair(a,b,left,right):
        for file in (a,b):
            with Image.open(file) as im:
                if im.size != (1280,720) or im.convert('RGB').getcolors(4) is not None:
                    raise ValueError(file)
        parts.append('<section>'+picture(a,left)+picture(b,right)+'</section>')

    ui = root/'native-encounters/windows'
    mart = root/'native-mart/windows'
    opts = root/'native-language-save/windows'
    for key, title in [('relay','Estúdios da rádio'),('scout','Escada sul'),('badges','Planalto Índigo'),
                       ('slateport-3','Orientação em Slateport'),('elm','Parceiro de batalha'),('league','Liga e transmissão'),
                       ('reports','Relatórios'),('engineer-return','Rota 113')]:
        name = key+'-ptbr.png'
        parts.append('<h3>'+title+'</h3>')
        if digest(before/name) == digest(hints/name):
            raise ValueError('Sem mudança em '+name)
        pair(before/name,hints/name,'Antes · 133','Depois · 134')
    parts.append('<h2 id="nome">Nomes de sete letras</h2>')
    for case in ('upper','lower'):
        pair(ui/f'name-en-{case}.png',ui/f'name-ptbr-{case}.png','EN','PT-BR')
    parts.append('<h2 id="loja">Compras em Viridian</h2>')
    for key,title in [('purchase','Compra'),('full','Sem espaço')]:
        pair(mart/f'{key}-ptbr.png',mart/f'{key}-exit-ptbr.png',title,'Após sair')
    parts.append('<h2 id="opcoes">Troca de idioma</h2>')
    for lang in ('ptbr','en'):
        pair(opts/lang/'before.png',opts/lang/'reloaded.png','Idioma inicial','Após reabrir')
    parts.append('<h2 id="historia">Missões · diálogos e recompensas</h2>')
    for key,title in [('full','Doces'),('balls-full','Dive Balls')]:
        pair(hints/f'{key}-ptbr.png',hints/f'{key}-ptbr-again.png',title+' · sem espaço',title+' · espaço liberado no teste')
    current = set()
    for pt in sorted(hints.glob('*-ptbr.png')):
        current.update([pt, hints/pt.name.replace('-ptbr.png','-en.png')])
        key = pt.name[:-9]
        parts.append('<details><summary>'+escape(key)+'</summary>')
        pair(pt,hints/f'{key}-en.png','PT-BR','EN')
        for lang in ('ptbr','en'):
            for frame in sorted(hints.glob(f'{key}-{lang}-*.png')):
                # A shorter dialogue may leave old page files from an earlier capture.
                if frame.stat().st_mtime_ns < (hints/f'{key}-{lang}.png').stat().st_mtime_ns:
                    continue
                current.add(frame)
                parts.append(picture(frame,frame.stem))
        parts.append('</details>')
    print(len(current), 'current pairs')
    for path in current:
        with Image.open(path) as a, Image.open(hints.parent/'linux'/path.name) as b:
            if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(path.name)
    page = '\n'.join(parts)+'</html>'
    print(page.count('<img '), 'images')
    (args.folder/'galeria.html').write_text(page,encoding='utf8')


if __name__ == '__main__':
    main()
