"""Build an offline before/after report for the stage 132 desktop captures."""
import argparse
from html import escape
import json
from pathlib import Path

from PIL import Image, ImageChops
from gallery_revision126 import GAME, picture
from test_native_dex import digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    before = args.folder / 'before'
    root = GAME/'output'
    hints = root/'native-hints/windows'
    save = root/'native-cancel-save/windows'
    deposit = root/'native-deposit/windows'
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 132</title><style>
body{font:17px/1.5 system-ui;color:#edf6fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px;image-rendering:pixelated}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Revisão 132</h1>
<p>Capturas nativas do Windows com comandos automatizados. Clique nas seções da campanha para ver as revisitas.</p>
<a href="#antes">Antes e depois</a> · <a href="#pc">Depósito</a> · <a href="#historia">Campanha</a>
<h2 id="antes">Antes e depois</h2><p>O cancelamento preservou os arquivos de teste. O jogo volta a abrir em outro processo no teste de recarga.</p>"""]

    def pair(a,b,left,right):
        for file in (a,b):
            with Image.open(file) as im:
                if im.size != (1280,720) or im.convert('RGB').getcolors(4) is not None:
                    raise ValueError(file)
        parts.append('<section>'+picture(a,left)+picture(b,right)+'</section>')

    for platform in ('windows','linux'):
        exe = root/'pc'/platform/('pokemon-g-world.exe' if platform == 'windows' else 'pokemon-g-world')
        report = json.loads((save.parent/platform/'results.json').read_text())
        if digest(exe) != report['executable_sha256']:
            raise ValueError('Outdated save captures')
    for a,b,title in [(before/'prompt.png',save/'ptbr/prompt.png','Confirmação de exclusão'),
                      (before/'pallet-rest-ptbr.png',hints/'pallet-rest-ptbr.png','Pallet · MÃE'),
                      (before/'refusal.png',root/'native-potion/windows/ptbr/refusal.png','Poção com HP cheio')]:
        with Image.open(a) as old, Image.open(b) as new:
            if not ImageChops.difference(old.convert('RGB'),new.convert('RGB')).getbbox():
                raise ValueError('Identical comparison '+title)
        parts.append('<h3>'+title+'</h3>')
        pair(a,b,'Antes · 131','Depois · 132')
    pair(save/'en/prompt.png',save/'ptbr/prompt.png','English','Português')
    parts.append('<h2 id="pc">Depósito de Pokémon</h2><p>O teste começa dentro de Depositar. O conteúdo da caixa e da equipe foi verificado após cada aviso e após voltar.</p>')
    for case,title in [('full','Caixa cheia'),('last','Último membro')]:
        for lang in ('ptbr','en'):
            pair(deposit/f'{case}-{lang}.png',deposit/f'{case}-{lang}-return.png',title+' · '+lang.upper(),'Após voltar')
    parts.append('<h2 id="historia">História e revisitas</h2><p>Os testes começam diante de cada NPC. Os retornos usam novas interações no mesmo cenário. A recompensa não duplicou.</p>')
    titles = [('pallet-rest','Pallet'),('ecruteak','Ecruteak'),('reporter','Goldenrod · repórter'),
              ('prize','Goldenrod · recompensa'),('replay','Goldenrod · retransmissão'),
              ('listener','New Mauville'),('high','Shoal · maré alta'),('low','Shoal · maré baixa'),
              ('high-return','Shoal · retorno na alta'),('low-return','Shoal · retorno na baixa'),
              ('engineer-return','Retorno ao engenheiro')]
    for name,title in titles:
        parts.append('<details><summary>'+escape(title)+'</summary>')
        for suffix,caption in [('', 'Diálogo'),('-page2','Página 2'),('-page3','Página 3'),('-again','Revisita')]:
            en,pt = [hints/f'{name}-{lang}{suffix}.png' for lang in ('en','ptbr')]
            if en.exists() and pt.exists():
                pair(en,pt,caption+' · EN',caption+' · PT-BR')
            elif pt.exists():
                parts.append(picture(pt,caption+' · PT-BR'))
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
