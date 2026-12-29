"""Embed local mGBA screenshots in a standalone comparison gallery."""
from gallery_campaign77 import OUT, picture
from PIL import Image

families = ('ledyba ledian',)
page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G World • De Viridian a Pewter</title>
<style>
body{margin:auto;max-width:980px;padding:20px;background:#f2f6f4;color:#133937;font:17px system-ui}
figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}
img{width:100%;height:auto;image-rendering:pixelated}figcaption{padding:8px 0}
details{background:white;padding:14px;margin:12px 0}summary{cursor:pointer;font-weight:bold}
h2{margin-top:2em}a{color:#076958}
</style><h1>Pokémon G World · Floresta de Viridian</h1>
<p>112 de 386 acompanhantes com poses direcionais. Comparações do mGBA em cenas de teste isoladas.
Abra cada espécie para ver os oito momentos da curva. A pose lateral é espelhada.</p>
<a href="#save">Ir para a campanha desde Pallet ↓</a>''']


def shot(label, path):
    with Image.open(OUT / (path + '.png')) as im:
        if im.size != (240, 160) or len(im.convert('RGB').getcolors(38400)) < (4 if path == "helpbefore79" else 12):
            raise ValueError(path)
    page.append(picture(label, path))


for family in families:
    page.append('<h2>Família de ' + family.split()[0].title() + '</h2>')
    for name in family.split():
        page.append('<details' + (' open' if name == 'ledyba' else '') +
                    '><summary>' + name.title() + '</summary><section>')
        for step in (14, 0, 2, 4, 6, 8, 10, 12):
            for version, title in [('pre', 'Antes'), ('post', 'Depois')]:
                shot(f'{title} · passo {step}', f'f79{version}/{name}/corner-case1-step{step}')
        page.append('</section></details>')
page.append('<h2 id="save">Campanha desde Pallet</h2><p>Mesmo save de Viridian. Encontros ativos, sem teleportes.</p><section>')
shot('Caminho pela floresta', 'forest79')
shot('Sammy intercepta a equipe', 'sammy79')
shot('Primeira tentativa', 'double79')
shot('Após duas capturas na volta', 'team79')
shot('Antes · R abriu a Ajuda', 'helpbefore79')
shot('Depois · R aplicou 252 no editor', 'helpafter79')
shot('Depois de vencer Sammy', 'won79')
shot('Chegada a Pewter', 'pewter79')
shot('Continue no Centro de Pewter', 'pewter79cold')
page.append('</section><h2>Boletim de Slateport</h2><p>Testes isolados com pré-requisitos preparados. As imagens mostram a mudança no diálogo e as pistas.</p>')
for lang in ('pt', 'en'):
    page.append(f'<h3>{lang.upper()}</h3><section>')
    for label, case in [('Antes da liberação', 10), ('Depois da liberação', 1), ('Mercado', 2), ('Museu', 3), ('Resolução', 5)]:
        shot(label, f'bulletin79{lang}/sea-case{case}-step{20 if case == 5 else 19}')
    page.append('</section>')
page.append('</html>')
(OUT / 'galeria79.html').write_text(''.join(page), encoding='utf-8')
