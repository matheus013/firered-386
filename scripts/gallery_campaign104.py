"""Bundle controlled paired captures from the two disposable mGBA builds."""
from base64 import b64encode
from pathlib import Path
import json
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "output"
ROOT = OUT / "compare104"
WEATHER = {"rain":"Chuva", "snow":"Neve", "sunny":"Sol", "rain_thunderstorm":"Tempestade",
           "downpour":"Chuva forte", "drought":"Seca", "shade":"Sombra", "none":"Neutro"}
TERRAIN = {"bulbasaur":"Grama", "pikachu":"Areia", "squirtle":"Poça", "charmander":"Água rasa",
           "magnemite":"Voo sobre a grama", "eevee":"Desnível"}


def capture(path):
    with Image.open(path) as image:
        assert image.size == (240, 160) and image.getcolors(16) is None, path
    return "data:image/png;base64," + b64encode(path.read_bytes()).decode()


def pair(label, name, folders=("forms2pre","forms2post")):
    frames = [[capture(ROOT/folder/"shots"/name/f"corner-case1-step{i}.png")
               for folder in folders] for i in range(14, -1, -2)]
    return [label, frames]


def main():
    data = [pair("Castform · " + label, "probe_castform_" + key) for key, label in WEATHER.items()]
    data += [pair(name.title()+" · "+label, name, ("terrain2pre","terrain3post"))
             for name,label in TERRAIN.items()]
    data += [pair("Unown · " + {"exclamation":"!", "question":"?"}.get(key,key.upper()),
                  "probe_unown_" + key) for key in [*"abcdefghijklmnopqrstuvwxyz","exclamation","question"]]
    locations = ("Dewford", "Olivine", "Cianwood", "Lake of Rage", "Mt. Silver · Neve", "Mt. Silver · Cume")
    for i, area in enumerate(locations, 1):
        data.append(["Mapa · " + area, [[capture(ROOT/f"weather{v}"/f"sea-case{i}-step2.png")
                                          for v in ("pre", "post")]]])
    assert len(data) == 48
    print("Frame pairs with different PNGs", [sum(a!=b for a,b in frames) for _,frames in data])
    (OUT/"galeria104.html").write_text(HTML.replace("__DATA__",json.dumps(data)),encoding="utf8")


HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Terrenos e formas</title><style>
body{margin:4vh auto;background:#091724;color:#f1f6fc;font:16px system-ui;padding:0 4vw;max-width:1120px}
header,nav,main{display:flex;align-items:center;gap:14px;flex-wrap:wrap}header{justify-content:space-between}
h1{font-size:clamp(24px,4vw,39px);margin:22px 0 10px}p{color:#b9cede;line-height:1.45}
button,select{font:inherit;padding:10px 13px;color:inherit;background:#142c42;border:1px solid #3b617e;border-radius:9px}
button,select,input{cursor:pointer}button:hover,button:focus{border-color:#62e5ce}
header,a,h3{color:#72e7cf}section{flex:1;min-width:min(320px,100%)}img{width:100%;image-rendering:pixelated;border-radius:9px}
input{accent-color:#72e7cf}small{letter-spacing:2px}h3{font-weight:500}#bar{margin-top:20px}
</style><header><small>G WORLD &nbsp; / &nbsp; 104</small><a href="gpu104/index.html">Comparar filtros em 4K ↗</a></header>
<h1>Terrenos e formas</h1><p id="hint"></p>
<nav><button id="prev" aria-label="Anterior">←</button><select id="pick" aria-label="Cena"></select>
<button id="next" aria-label="Próxima">→</button><span id="num"></span></nav>
<main><section><h3>Antes · 103</h3><img id="old" alt="Etapa anterior"></section>
<section><h3>Depois · 104</h3><img id="now" alt="Etapa atual"></section></main>
<nav id="bar"><button id="play">Reproduzir</button><input id="step" aria-label="Quadro" type="range" min="0" max="7">
<span id="pos"></span></nav>
<p>Capturas do mGBA em Dewford com condições controladas. As sequências têm oito amostras de um passo. Os seis mapas mostram o fim do percurso. As setas do teclado trocam de cena.</p>
<script>
const data=__DATA__, q=id=>document.getElementById(id);
let index=0, tick=4, playing=false;
data.forEach(([name],i)=>q('pick').add(new Option(name,i)));
function draw(){
 let fixed=index>=42;
 q('bar').style.display=fixed?'none':'flex';
 let f=data[index][1][fixed?0:tick];q('old').src=f[0];q('now').src=f[1];q('step').value=tick;
 q('pos').textContent='Quadro '+(tick+1)+' / 8';q('play').textContent=playing?'Pausar':'Reproduzir';
 q('num').textContent=(index+1)+' / '+data.length;
 q('hint').textContent=fixed?'Clima do mapa no mGBA, sem substituir a condição meteorológica. Em Dewford, o telhado encobre parte da cena.':index<8?'O teste altera o clima no meio do passo. Compare a forma de Castform nos últimos quadros.':
 index<14?'Observe a altura dos passos. Magnemite mantém a flutuação. O teste de Eevee mede a camada de desenho.':
 'O teste confirma que o novo pacote preserva esta forma de Unown. As imagens podem ser idênticas.';
}
function scene(n){index=(n+data.length)%data.length;q('pick').value=index;tick=index===9||index===13?5:4;draw()}
q('pick').onchange=e=>scene(+e.target.value);q('prev').onclick=()=>scene(index-1);q('next').onclick=()=>scene(index+1);
q('play').onclick=()=>{playing=!playing;draw()};q('step').oninput=e=>{playing=false;tick=+e.target.value;draw()};
document.onkeydown=e=>{if(e.target.matches('select,input'))return;if(e.key==='ArrowRight')scene(index+1);if(e.key==='ArrowLeft')scene(index-1)};
setInterval(()=>{if(playing&&index<42){tick=(tick+1)%8;draw()}},210);draw();
</script></html>"""

if __name__ == "__main__":
    main()
