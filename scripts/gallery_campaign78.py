"""Embed local mGBA screenshots in a standalone comparison gallery."""
from gallery_campaign77 import OUT, picture
from PIL import Image

families = ('caterpie metapod butterfree', 'weedle kakuna beedrill',
            'wurmple silcoon beautifly cascoon dustox')
page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G World â€¢ Floresta de Viridian</title>
<style>
body{margin:auto;max-width:980px;padding:20px;background:#f2f6f4;color:#133937;font:17px system-ui}
figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}
img{width:100%;height:auto;image-rendering:pixelated}figcaption{padding:8px 0}
details{background:white;padding:14px;margin:12px 0}summary{cursor:pointer;font-weight:bold}
h2{margin-top:2em}a{color:#076958}
</style><h1>PokÃ©mon G World Â· Floresta de Viridian</h1>
<p>110 de 386 acompanhantes com poses direcionais. ComparaÃ§Ãµes do mGBA em cenas de teste isoladas.
Abra cada espÃ©cie para ver os oito momentos da curva. A pose lateral Ã© espelhada.</p>
<a href="#save">Ir para a campanha desde Pallet â†“</a>''']


def shot(label, path):
    with Image.open(OUT / (path + '.png')) as im:
        if im.size != (240, 160) or len(im.convert('RGB').getcolors(38400)) < 12:
            raise ValueError(path)
    page.append(picture(label, path))


for family in families:
    page.append('<h2>FamÃ­lia de ' + family.split()[0].title() + '</h2>')
    for name in family.split():
        page.append('<details' + (' open' if name == 'caterpie' else '') +
                    '><summary>' + name.title() + '</summary><section>')
        for step in (14, 0, 2, 4, 6, 8, 10, 12):
            for version, title in [('pre', 'Antes'), ('post', 'Depois')]:
                shot(f'{title} Â· passo {step}', f'f78{version}/{name}/corner-case1-step{step}')
        page.append('</section></details>')
page.append('<h2 id="save">Campanha Â· Kanto</h2><p>Jogo salvo pelo menu e carregado apÃ³s reiniciar. Johto e Hoenn ainda pendentes nesta partida.</p><section>')
shot('Antes de reiniciar', 'forest78')
shot('Depois de escolher Continue', 'resume78')
shot('Encontro selvagem apÃ³s a retomada', 'battle78')
shot('Pikachu na floresta', 'pika78')
shot('Retorno após a derrota', 'center78')
shot('Novo save em Viridian', 'saved78')
page.append('</section></html>')
(OUT / 'galeria78.html').write_text(''.join(page), encoding='utf-8')
