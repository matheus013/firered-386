"""Generate the offline bilingual review from clean stage 136 captures."""
import argparse
from html import escape
from pathlib import Path

from PIL import Image, ImageChops
from gallery_revision126 import GAME, picture

TITLE = {
    'mom-boy': 'Pallet · mãe do treinador', 'mom-girl': 'Pallet · mãe da treinadora',
    'ship-early': 'Contato com a usina', 'ship-log': 'Diário do capitão',
    'wire': 'Origem do ruído', 'repair': 'Reparo do cabo', 'repair-return': 'Aviso ao técnico',
    'channel-clear': 'Canal liberado', 'bell-air': 'Transmissão do Mt. Silver',
    'bell-return': 'Notícia entregue', 'olivine-report': 'Chegada ao porto',
    'signal': 'Chamado de socorro', 'balls-full': 'Recompensa sem espaço',
    'high': 'Maré alta', 'low': 'Maré baixa', 'ampharos-request': 'Pedido de remédio',
    'ampharos-light': 'Farol aceso', 'ampharos-fog': 'Navio na neblina',
    'ampharos-quiz': 'Pergunta no farol', 'echo-code': 'Código dos sinais',
    'echo-short': 'Sinal incorreto', 'echo-long': 'Confirmação do sinal',
    'echo-success': 'Resgate concluído', 'echo-full': 'Recompensa com inventário cheio',
    'herbs-tip': 'Pista da herborista', 'herbs-mix': 'Preparo do remédio',
    'herbs-carry': 'Transporte do frasco', 'herbs-thanks': 'Agradecimento',
}

HEADER = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 136</title><style>
body{background:#091420;color:#e7f3ff;font:16px/1.5 system-ui;max-width:1180px;margin:auto;padding:3vw}
nav{display:flex;gap:1em;flex-wrap:wrap;background:#091420;padding:12px 0;position:sticky;top:0}
a,figcaption{color:#72e5c8}h2{margin-top:2em;scroll-margin-top:6em}
section{display:grid;grid-template-columns:1fr 1fr;gap:14px}
figure,details{background:#15283b;margin:6px 0;padding:12px;border-radius:10px}
img{width:100%;image-rendering:pixelated;display:block;margin-top:10px}
summary{cursor:pointer}summary:focus-visible,a:focus-visible{outline:3px solid #fac766}
@media(max-width:700px){section{grid-template-columns:1fr}nav{position:static}}</style>
<h1>G World · Revisão 136</h1><nav><a href="#diff">Antes e depois</a>
<a href="#bolsa">Bolsa</a><a href="#loja">Vendas</a><a href="#pc">Diálogos</a><a href="#gba">GBA</a></nav>
<p>Capturas de testes com comandos programados. Abra cada seção para acompanhar a conversa.</p>
<h2 id="diff">Antes e depois · Windows</h2>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    root = GAME/'output'
    hints = root/'native-hints/build136/windows'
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
    for key in TITLE:
        if key == 'high':
            break
        suffix = '-page2' if key.startswith('mom-') else '-again' if key=='balls-full' else ''
        name = key+'-ptbr'+suffix+'.png'
        old = folder/'before'/name
        with Image.open(old) as a, Image.open(hints/name) as b:
            if not ImageChops.difference(a.convert('RGB'), b.convert('RGB')).getbbox():
                raise ValueError('Sem diferença em '+name)
        parts.append('<h3>'+TITLE[key]+'</h3>')
        pair(old,hints/name,'Antes · 135','Depois · 136')
    parts.append('<h2 id="bolsa">Bolsa fora de batalha</h2>')
    bag = root/'native-field-bag/windows'
    for key in ['menu','items','key-items','balls','back']:
        pair(bag/'ptbr'/(key+'.png'),bag/'en'/(key+'.png'))
    parts.append('<h3>Windows · botões programados</h3>')
    pad = root/'native-pad-bag/windows'
    pair(bag/'ptbr/items.png',pad/'ptbr/items.png','Botões GBA','Mapeamento XInput simulado')
    parts.append('<h2 id="loja">Venda e cancelamento</h2>')
    mart = root/'native-mart/windows'
    parts.append('<h3>Nomes de medicamentos · venda em português</h3>')
    for key in ('sale-offer', 'sale-receipt'):
        filename = key+'-ptbr.png'
        with Image.open(folder/'before'/filename) as old, Image.open(mart/filename) as new:
            if not ImageChops.difference(old.convert('RGB'), new.convert('RGB')).getbbox():
                raise ValueError('Medicamento sem alteração visual')
        pair(folder/'before'/filename,mart/filename,'Antes · 136','Depois · 136b')
    final = root/'native-hints/build136b/windows'
    pair(folder/'before/herbs-tip-ptbr.png',final/'herbs-tip-ptbr.png','Antes · 136','Depois · 136b')
    pair(folder/'ampharos_care/pt/sea-case2-step20.png',folder/'medicine/pt/sea-case2-step20.png',
         'GBA · 136','GBA · 136b')
    for key in ['sale-offer','sale-receipt','sale-exit','sale-cancel-exit']:
        pair(mart/(key+'-ptbr.png'),mart/(key+'-en.png'))
    parts.append('<h2 id="pc">Diálogos · Windows · bateria 136</h2>')
    for key, label in TITLE.items():
        parts.append('<details><summary>'+escape(label)+'</summary>')
        pair(hints/f'{key}-ptbr.png', hints/f'{key}-en.png')
        for lang in ('ptbr','en'):
            for extra in sorted(hints.glob(f'{key}-{lang}-*.png')):
                parts.append(show(extra,extra.stem))
        parts.append('</details>')
    parts.append('<h2 id="gba">GBA · mGBA em 240 × 160 · bateria 136</h2>')
    for suite,title,total in [('ampharos_care','Tratamento de Ampharos',8),
                              ('olivine_bulletin','Boletim de Olivine',13)]:
        for i in range(1,total+1):
            parts.append(f'<details><summary>{title} · {i}</summary>')
            name = f'sea-case{i}-step20.png'
            pair(folder/suite/'pt'/name,folder/suite/'en'/name)
            parts.append('</details>')
    html = '\n'.join(parts)+'</html>'
    (folder/'galeria.html').write_text(html, encoding='utf8')
    print(len(files), 'pares', html.count('<img '), 'imagens')


if __name__ == '__main__':
    main()
