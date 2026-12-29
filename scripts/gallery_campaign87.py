"""Create a local, self-contained HTML viewer for the 386 paired mGBA runs."""
from pathlib import Path
from base64 import b64encode
import json
from PIL import Image
from import_partner_pack import GAME

out = GAME.parents[1]/'output'
rows = []
for folder in sorted((out/'checked87').iterdir()):
    if not folder.is_dir():
        continue
    frames = []
    for step in (6, 0):
        for test in ('before87', 'checked87'):
            path = out/test/folder.name/f'corner-case1-step{step}.png'
            with Image.open(path) as im:
                assert im.size == (240,160) and len(im.convert('RGB').getcolors(38400)) >= 12, path
            frames.append(b64encode(path.read_bytes()).decode())
    rows.append([folder.name.replace('_',' ').title(), *frames])
assert len(rows) == 386
html = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · 386 acompanhantes</title>
<style>
body{background:#0c1722;color:#ecf4ff;font:17px system-ui;max-width:1150px;margin:auto;padding:3vw}
h1{font-size:clamp(23px,4vw,42px);margin:.4em 0}small,a{color:#67e7c7}
nav{display:flex;gap:.6rem;align-items:center;flex-wrap:wrap;margin:1rem 0}
button,input,select{font:inherit;color:inherit;border:1px solid #456079;border-radius:.6rem;padding:.5rem;background:#152a3d;max-width:100%}
button{cursor:pointer}button:hover,button[aria-pressed=true]{background:#65dfba;color:#071628}
main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2%}
img{width:100%;image-rendering:pixelated;border-radius:.5rem;margin-top:.5em}
figure{margin:0}p{color:#b3c5d4}
@media(max-width:650px){main{grid-template-columns:1fr}}
</style>
<small>POKÉMON G WORLD · ETAPA 87</small><h1>386 acompanhantes em 32×32</h1>
<p>Capturas do mGBA em Dewford. Use as setas do teclado para trocar de espécie.</p>
<nav><input id="query" type="search" placeholder="Buscar por nome" aria-label="Buscar por nome">
<select id="species" aria-label="Espécie"></select>
<button id="prev">← Anterior</button><button id="next">Próxima →</button><small id="counter"></small></nav>
<nav><button id="curve">Curva · quadro 6</button><button id="still">Parado · quadro 0</button></nav>
<main><figure>Antes · G World<img id="old" alt="Antes"></figure><figure>Depois · Merrp<img id="updated" alt="Depois"></figure></main>
<nav><a href="people87.html">Personagens</a><a href="efeitos87.html">Grama e setas</a><a href="itens87.html">Itens</a></nav>
<script>
const data=DATASET;
const el=id=>document.getElementById(id);
let pose=1;
const select=el('species');
function render(){
 const row=data[select.value];
 el('counter').textContent=row ? (select.selectedIndex+1)+' / '+select.length : 'Sem resultados';
 document.querySelector('main').hidden=!row;
 document.querySelector('main').style.display=row?'grid':'none';
 if(!row)return;
 el('old').src='data:image/png;base64,'+row[pose];
 el('updated').src='data:image/png;base64,'+row[pose+1];
 el('curve').setAttribute('aria-pressed',pose===1);
 el('still').setAttribute('aria-pressed',pose===3);
}
function filter(){
 const search=el('query').value.toLowerCase().trim();
 select.replaceChildren();
 data.forEach(([name],i)=>{if(name.toLowerCase().includes(search))select.add(new Option(name,i))});
 render()
}
function move(n){if(select.length){select.selectedIndex=(select.selectedIndex+n+select.length)%select.length;render()}}
el('query').oninput=filter;select.onchange=render;
el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);
el('curve').onclick=()=>{pose=1;render()};el('still').onclick=()=>{pose=3;render()};
document.onkeydown=e=>{if(e.target.matches('input,select'))return;if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1)};
filter();select.value=data.findIndex(r=>r[0]==='Spearow');render();
</script></html>"""
(out/'galeria87.html').write_text(html.replace('DATASET',json.dumps(rows)),encoding='utf8')
print(len(rows)*4,'captures')
