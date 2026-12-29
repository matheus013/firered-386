"""Show isolated field tests without presenting the geometry fixture as game art."""
from gallery_campaign77 import OUT, picture

page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G World · Etapa 86</title><style>
body{margin:3em auto;padding:0 4%;max-width:1040px;background:#101827;color:#f0f5ff;font:17px system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:1em}
figure{margin:0}img{width:100%;height:auto;image-rendering:pixelated}
h2,figcaption,a{color:#65ead2}figcaption{margin-bottom:.5em}</style>
<h1>G World · Etapa 86</h1>
<p>Com o acompanhante à frente, segure B e aperte A. Cenas de teste em Dewford.</p>''']
for i, title in [(1, 'Amizade em 70'), (3, 'Amizade em 220')]:
    page.append(f'<h2>{title}</h2><section>')
    page.append(picture('Português', f'talk86/sea-case{i+1}-step30'))
    page.append(picture('Inglês', f'talk86/sea-case{i}-step30'))
    page.append('</section>')
page.append('<h2>Teste técnico · 32×32</h2><p>O contorno marca o espaço de desenho. É uma figura de teste, sem arte nova.</p><section>')
page.append(picture('Folha atual de 16×16', 'talk86/sea-case1-step30'))
page.append(picture('Limites do quadro de 32×32', 'fixture86b'))
page.append('</section></html>')
(OUT/'galeria86.html').write_text(''.join(page), encoding='utf8')
