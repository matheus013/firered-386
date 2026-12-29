"""Build the self-contained gallery from local test captures."""
from html import escape
from PIL import Image
from gallery_campaign77 import OUT, picture


def capture(label, path):
    with Image.open(OUT / f'{path}.png') as im:
        if im.size != (240, 160) or len(im.convert('RGB').getcolors(38400)) < 12:
            raise ValueError(f'Invalid screenshot: {path}')
    return picture(label, path)


def comparison(name):
    frames = []
    for step in range(0, 16, 2):
        path = f'{name}/corner-case1-step{step}'
        pair = capture('Antes', 'f82pre/' + path) + capture('Depois', 'f82post/' + path)
        frames.append(f'<section>{pair}</section>')
    return f'<article><h3>{escape(name.title())}</h3>' + ''.join(frames) + '</article>'


def scenes(title, items):
    return f'<h2>{escape(title)}</h2><section>' + ''.join(capture(*item) for item in items) + '</section>'


page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pokémon G World · Contratos e combate</title>
<style>
body{background:#eff5f2;color:#163d39;max-width:990px;margin:auto;padding:20px;font:17px/1.45 system-ui}
strong,h3{color:#006556}h1,h2,h3{line-height:1.15;margin:1em 0 .4em}
article{background:white;border-radius:14px;padding:16px;margin:18px 0}article h3{margin-top:0}
section{display:grid;grid-template-columns:1fr 1fr;gap:12px}section[hidden]{display:none}
figure{margin:0}figcaption{padding:7px 0}img{width:100%;height:auto;image-rendering:pixelated}
button{cursor:pointer;padding:6px 14px;border-radius:20px;border:1px solid #06695a;color:#06695a;background:white;font:inherit}
button[aria-pressed=true]{background:#06695a;color:white}nav{display:flex;flex-wrap:wrap;gap:6px}
@media(max-width:580px){section{grid-template-columns:1fr}}
</style><strong>POKÉMON G WORLD &nbsp; / &nbsp; 82</strong><h1>Contratos e combate</h1>
<p>Capturas de testes isolados no mGBA. Selecione um passo para comparar a mesma curva nas duas versões. As poses laterais usam espelhamento.</p>''']
page.extend(comparison(name) for name in ('paras', 'parasect'))
page.append(scenes('Rota 121 · contratos', [
    ('Antes da Liga', 'contracts82pt/sea-case9-step19'),
    ('Depois da Liga', 'contracts82pt/sea-case1-step19'),
    ('Alpha · cota de captura esgotada', 'contracts82battle/sea-case1-step35'),
    ('Raid · cota de captura esgotada', 'contracts82battle/sea-case2-step35'),
    ('Recompensa do Alpha', 'contracts82pt/sea-case5-step19'),
    ('Recompensa da raid', 'contracts82pt/sea-case7-step19'),
]))
page.append(scenes('Slateport · alternativa de combate', [
    ('Antes do boletim', 'guard82pt/sea-case1-step19'),
    ('Depois de aceitar', 'guard82pt/sea-case2-step19'),
    ('Escolha do jogador', 'guard82pt/sea-case2-step21'),
    ('Combate em cenário preparado', 'guard82pt/sea-case2-step20'),
    ('Vitória sem captura', 'guard82pt/sea-case2-step22'),
    ('Retorno ao piloto', 'guard82pt/sea-case8-step19'),
]))
page.append('''<script>
for(const group of document.querySelectorAll('article')){
 const frames=[...group.querySelectorAll('section')], nav=document.createElement('nav');
 nav.setAttribute('aria-label','Passo de '+group.querySelector('h3').textContent);
 group.querySelector('h3').after(nav);
 frames.forEach((panel,i)=>{
  const button=document.createElement('button');
  button.textContent=2*i;
  button.onclick=()=>frames.forEach((frame,j)=>{
   frame.hidden=i!==j;
   nav.children[j].setAttribute('aria-pressed',String(i===j));
  });
  nav.append(button);
 });
 nav.lastChild.click();
}
</script></html>''')
(OUT / 'galeria82.html').write_text(''.join(page), encoding='utf-8')
