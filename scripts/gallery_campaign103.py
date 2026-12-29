"""Bundle paired local mGBA shots. No ROM, save or sprite pack in Git."""
from base64 import b64encode
import json
from pathlib import Path
from PIL import Image

out = Path(__file__).resolve().parents[1] / "output"
captures = out / "compare103"


def frame(path):
    with Image.open(path) as image:
        assert image.size == (240, 160) and image.getcolors(16) is None, path
    return "data:image/png;base64," + b64encode(path.read_bytes()).decode()


def scenes():
    for species in ("rayquaza", "groudon", "kyogre", "magikarp", "magnemite", "ponyta"):
        yield species.title(), [[frame(captures / folder / species / f"corner-case1-step{i}.png")
                                 for folder in ("idle2pre", "idle2post")] for i in range(0, 80, 4)]
    leaders = ["Falkner", "Bugsy", "Whitney", "Morty", "Chuck", "Jasmine · antes da cura",
               "Pryce", "Clair", "Roxanne", "Brawly", "Wattson", "Flannery", "Norman",
               "Winona", "Tate e Liza", "Juan", "Liga · sem Brawly", "Liga · sem Wallace",
               "Liga · livro disponível", "Liga · epílogo", "Jasmine · após a cura"]
    for i, title in enumerate(leaders, 1):
        yield title, [[frame(captures / folder / f"sea-case{i}-step20.png")
                       for folder in ("pregy2", "gy2")]]


html = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Etapa 103</title>
<style>
body{background:#0b1420;color:#e9f4ff;font:16px system-ui;margin:4vw auto;padding:0 4vw;max-width:1150px}
header,nav,section{display:flex;gap:14px;align-items:center;flex-wrap:wrap}
header{justify-content:space-between}a,small{color:#66eed3}
button,select{padding:10px 14px;border:1px solid #376378;border-radius:9px;background:#13293b;color:inherit;font:inherit}
button{cursor:pointer}button:hover{color:#66eed3}article{flex:1;min-width:min(320px,100%)}
img{width:100%;image-rendering:pixelated;border-radius:10px}input{accent-color:#66eed3}p{color:#b3ccdc}
</style><header><small>POKÉMON G WORLD &nbsp; / &nbsp; 103</small><a href="hd103.html">Filtro 4× no PC ↗</a></header>
<h1>Movimento e revisitas</h1>
<p>Capturas do mGBA em cenários preparados. As animações mostram uma amostra a cada quatro quadros em câmera lenta.</p>
<nav><button id="prev">←</button><select aria-label="Cena" id="scene"></select><button id="next">→</button>
<button id="play">Pausar</button><input aria-label="Quadro" type="range" min="0" max="19" id="seek"><span id="pos"></span></nav>
<section><article><h3>Antes · etapa 102</h3><img alt="Antes" id="before"></article>
<article><h3>Depois · etapa 103</h3><img alt="Depois" id="after"></article></section>
<p>Escolha uma espécie, um líder ou um estado da Liga. Use as setas para trocar de cena.</p>
<hr><h2>Curvas · 386 espécies</h2>
<p>Etapa 103 no mGBA. Selecione uma espécie e deslize para ver os oito quadros da curva em Dewford.</p>
<select id="dex" aria-label="Espécie"></select> <input id="turn" type="range" aria-label="Curva" min="0" max="7" value="3">
<article style="max-width:560px;margin-top:1em"><img id="curve" alt="Curva em Dewford"></article>
<script>
const dex=document.querySelector('#dex'), turn=document.querySelector('#turn');
DEX_LIST.forEach(n=>dex.add(new Option(n.replaceAll('_',' '),n)));
function showTurn(){document.querySelector('#curve').src='compare103/curves/'+dex.value+'/corner-case1-step'+(turn.value*2)+'.png'}
dex.onchange=turn.oninput=showTurn;showTurn();
const data=SCENES;
let index=0,tick=10,running=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const pick=document.querySelector('#scene'), slider=document.querySelector('#seek'), btn=document.querySelector('#play');
data.forEach(([title],i)=>pick.add(new Option(title,i)));
function draw(){
 const frames=data[index][1], anim=frames.length>1;
 tick%=frames.length;slider.value=tick;slider.hidden=btn.hidden=!anim;
 document.querySelector('#before').src=frames[tick][0];document.querySelector('#after').src=frames[tick][1];
 document.querySelector('#pos').textContent=anim?'Quadro '+tick*4:(index+1)+' / '+data.length;
 btn.textContent=running?'Pausar':'Reproduzir';
}
function move(n){index=(n+data.length)%data.length;pick.value=index;tick=10;draw()}
pick.onchange=()=>move(+pick.value);
document.querySelector('#prev').onclick=()=>move(index-1);
document.querySelector('#next').onclick=()=>move(index+1);
btn.onclick=()=>{running=!running;draw()};
slider.oninput=()=>{running=false;tick=+slider.value;draw()};
document.onkeydown=e=>{if(e.target.matches('select,input'))return;if(e.key==='ArrowRight')move(index+1);if(e.key==='ArrowLeft')move(index-1)};
setInterval(()=>{if(running&&data[index][1].length>1){tick++;draw()}},155);draw();
</script></html>"""
if __name__ == "__main__":
    species = sorted(p.name for p in (captures / "curves").iterdir() if p.is_dir())
    assert len(species) == 386
    for name in species:
        for i in range(0, 16, 2):
            frame(captures / "curves" / name / f"corner-case1-step{i}.png")
    html = html.replace("DEX_LIST", json.dumps(species))
    (out / "galeria103.html").write_text(html.replace("SCENES", json.dumps(list(scenes()))), encoding="utf8")
