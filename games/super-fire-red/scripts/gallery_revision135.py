"""Build an offline before/after report for the stage 135 desktop captures."""
import argparse
from html import escape
from pathlib import Path

from PIL import Image, ImageChops
from test_native_campaign_hints import CASES
from test_story_links import VIEWS
from gallery_revision126 import GAME, picture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    before = args.folder / 'before'
    root = GAME/'output'
    hints = root/'native-hints/build135/windows'
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 135</title><style>
body{font:17px/1.5 system-ui;color:#edf6fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px;image-rendering:pixelated}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Revisão 135</h1>
<p>Windows nativo e mGBA. Use os links para comparar os estados.</p>
<a href="#revisao">Revisão</a> · <a href="#gba">GBA</a> · <a href="#loja">Compras</a> · <a href="#opcoes">Idioma</a> · <a href="#historia">Missões</a>
<h2 id="revisao">Diálogos em contexto</h2>
<p>Antes e depois mostram o mesmo ponto da conversa. Abra as missões no fim da página para acompanhar as próximas falas.</p>"""]

    def pair(a,b,left,right):
        for file in (a,b):
            with Image.open(file) as im:
                if im.size not in ((1280,720), (240,160)) or im.convert('RGB').getcolors(4) is not None:
                    raise ValueError(file)
        parts.append('<section>'+picture(a,left)+picture(b,right)+'</section>')

    names = {case[0] for case in CASES} - {'devon-lab', 'birch-port'}
    files = {p.name for p in hints.glob('*.png')}
    if files != {p.name for p in (hints.parent/'linux').glob('*.png')}:
        raise ValueError('Conjuntos de imagens incompatíveis')
    for name in files:
        with Image.open(hints/name) as a, Image.open(hints.parent/'linux'/name) as b:
            if a.size != b.size or ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(name)
    print(len(files), 'pares de imagens')
    final = root/'native-hints/build135c/windows'
    for key, title in [
        ('slateport-5','Recepção da Devon'), ('slateport-10','Válvula na caverna'),
        ('slateport-14','Ordem dos esconderijos'), ('slateport-16','Escolta'),
        ('slateport-17','Insígnias e Liga'), ('tv-ferry-ptbr-page2','Embarque em Vermilion'),
        ('tv-guides','Balcões regionais'), ('tv-hoenn','Resultados de Johto'),
        ('tv-reporter','Equipe de campo'), ('tv-hall','Relatórios'),
        ('tv-coach','Próxima transmissão'), ('tv-light','Farol de Olivine'),
        ('tv-studio','Ever Grande'), ('tv-sailors','Retorno ao porto')]:
        name = key+('.png' if '-ptbr-' in key else '-ptbr.png')
        after = final if key == 'slateport-5' else hints
        with Image.open(before/name) as a, Image.open(after/name) as b:
            if not ImageChops.difference(a.convert('RGB'), b.convert('RGB')).getbbox():
                raise ValueError('Imagem inalterada '+name)
        parts.append('<h3>'+title+'</h3>')
        pair(before/name,after/name,'Antes · 134b','Depois · 135c' if after == final else 'Depois · 135')
    revised = root/'native-hints/build135b/windows'
    for name in revised.glob('*.png'):
        with Image.open(name) as a, Image.open(revised.parent/'linux'/name.name) as b:
            if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(name)
    parts.append('<h2>Indicações de andar · revisão 135b</h2>')
    for key in ('bell','olivine-listen','olivine-upstairs'):
        name = key+'-ptbr.png'
        pair(hints/name,revised/name,'Antes · 135','Depois · 135b')
        for extra in sorted(revised.glob(key+'-ptbr-page*.png')):
            parts.append(picture(extra,'Continuação · 135b'))
    for frame in final.glob('*.png'):
        with Image.open(frame) as a, Image.open(final.parent/'linux'/frame.name) as b:
            if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(frame)
    parts.append('<h2>Revisão final · 135c</h2>')
    for key in ('devon-lab','birch-port','slateport-5'):
        pair(final/f'{key}-ptbr.png',final/f'{key}-en.png','PT-BR','EN')
        for frame in sorted(final.glob(key+'-ptbr-page*.png')):
            parts.append(picture(frame,'Continuação'))
    parts.append('<h2 id="loja">Cancelar uma compra</h2>')
    mart = root/'native-mart/windows'
    for step in ['prompt','list','exit']:
        pair(mart/f'cancel-{step}-ptbr.png',mart/f'cancel-{step}-en.png','PT-BR','EN')
    parts.append('<h2 id="opcoes">Cancelar o salvamento</h2>')
    for lang in ['ptbr','en']:
        opt = root/'native-language-cancel/windows'/lang
        pair(opt/'changed.png',opt/'reloaded.png','Mudança durante a sessão','Idioma após reiniciar')
    parts.append('<h2 id="gba">GBA · mGBA em 240 × 160</h2>')
    for i in range(1,20):
        name = f'sea-case{i}-step20.png'
        title = VIEWS[i-1][0] if i <= len(VIEWS) else 'TV de Pallet · variante '+str(i-len(VIEWS))
        parts.append('<details><summary>'+escape(title)+'</summary>')
        pair(args.folder/'story-pt'/name,args.folder/'story-en'/name,'PT-BR','EN')
        parts.append('</details>')
    parts.append('<h2 id="historia">História · PC nativo · primeira bateria 135</h2>')
    for key in sorted(names):
        parts.append('<details><summary>'+escape(key)+'</summary>')
        pair(hints/f'{key}-ptbr.png',hints/f'{key}-en.png','PT-BR','EN')
        for lang in ('ptbr','en'):
            for frame in sorted(hints.glob(f'{key}-{lang}-*.png')):
                parts.append(picture(frame,frame.stem))
        parts.append('</details>')
    page = '\n'.join(parts)+'</html>'
    print(page.count('<img '), 'images')
    (args.folder/'galeria.html').write_text(page,encoding='utf8')


if __name__ == '__main__':
    main()
