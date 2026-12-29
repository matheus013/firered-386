"""Embed local mGBA and Windows screenshots in a standalone comparison gallery."""
from gallery_campaign77 import OUT, picture
from PIL import Image

families = ('spinarak ariados', 'venonat venomoth')
page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G World • Três portos</title>
<style>
body{margin:auto;max-width:980px;padding:20px;background:#f2f6f4;color:#133937;font:17px system-ui}
figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}
img{width:100%;height:auto;image-rendering:pixelated}figcaption{padding:8px 0}
details{background:white;padding:14px;margin:12px 0}summary{cursor:pointer;font-weight:bold}
h2{margin-top:2em}a{color:#076958}
</style><h1>Pokémon G World · Três portos</h1>
<p>116 de 386 acompanhantes com poses direcionais. Comparações do mGBA em cenas de teste isoladas.
Abra cada espécie para ver os oito momentos da curva. A pose lateral é espelhada.</p>
<a href="#save">Ir para a campanha desde Pallet ↓</a>''']


def shot(label, path):
    with Image.open(OUT / (path + '.png')) as im:
        if im.size != (240, 160) or len(im.convert('RGB').getcolors(38400)) < 12:
            raise ValueError(path)
    page.append(picture(label, path))


for stage, family in enumerate(families, 80):
    page.append('<h2>Família de ' + family.split()[0].title() + '</h2>')
    for name in family.split():
        page.append('<details' + (' open' if name == 'spinarak' else '') +
                    '><summary>' + name.title() + '</summary><section>')
        for step in (14, 0, 2, 4, 6, 8, 10, 12):
            for version, title in [('pre', 'Antes'), ('post', 'Depois')]:
                shot(f'{title} · passo {step}', f'f{stage}{version}/{name}/corner-case1-step{step}')
        page.append('</section></details>')
page.append('<h2 id="save">Campanha desde Pallet</h2><p>Mesmo save de Pallet retomado em Pewter. Encontros ativos, sem teleportes.</p><section>')
shot('Equipe no início', 'team80')
shot('Depois de Liam', 'evolution80')
shot('Antes de falar com Brock', 'gym80')
shot('Primeira tentativa', 'brock80')
shot('Com Bellsprout na dupla', 'teamafter80')
shot('Wartortle antes da revanche', 'wartortle80')
shot('Equipe da vitória', 'trained80')
shot('Último adversário', 'onix80')
shot('Após vencer Brock', 'brockwon80')
shot('Saída para a Rota 3', 'route380')
shot('Primeira insígnia · Rota 4', 'route480')
shot('Equipe da Rota 4', 'teamroute480')
shot('Equipe Rocket · Mt. Moon', 'rocket80')
page.append('</section><h2>Boletim de Olivine</h2><p>Testes isolados com pré-requisitos preparados. As imagens mostram a mudança no diálogo e as pistas.</p>')
for lang in ('pt', 'en'):
    page.append(f'<h3>{lang.upper()}</h3><section>')
    for label, case in [('Antes da liberação', 8), ('Depois da liberação', 1), ('Pista', 2), ('Resolução', 5)]:
        shot(label, f'olivine80{lang}/sea-case{case}-step{20 if case == 5 else 19}')
    page.append('</section>')
page.append('<h2>Vermilion e Goldenrod</h2><p>Testes isolados · controle de acesso, pistas e encerramento</p>')
for lang in ('pt', 'en'):
    page.append(f'<h3>{lang.upper()}</h3><section>')
    for label, case in [('Antes', 8), ('Depois', 1), ('Testemunha', 2), ('Resgate', 4),
                        ('Homenagem', 5), ('Após recarregar', 6)]:
        shot(label, f'vermilion80{lang}/sea-case{case}-step{20 if case == 4 else 19}')
    page.append('</section>')
page.append('<h2>PC nativo · Windows</h2><p>Importação e recarga de uma cópia do save de Pewter.</p><section>')
for suffix, label in [('import', 'Importação'), ('reload', 'Após salvar e reiniciar')]:
    page.append(picture(label, 'windows81-' + suffix).replace('height="160"', 'height="135"'))
page.append('</section></html>')
(OUT / 'galeria81.html').write_text(''.join(page), encoding='utf-8')
