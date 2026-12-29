"""Compare paired, unmodified mGBA screenshots using an offline frame viewer."""
import base64
import json
from pathlib import Path

from PIL import Image

from gallery_campaign77 import picture

OUT = Path(__file__).resolve().parents[1] / "output"
SPECIES = ("dratini", "dragonair", "ekans", "arbok", "seviper", "dunsparce",
           "onix", "steelix", "rayquaza", "azurill")


def collect(roster=SPECIES, folders=("before90", "after90")):
    data = {}
    for species in roster:
        frames = []
        for step in range(0, 16, 2):
            pair, pixels = [], []
            for folder in folders:
                path = OUT / folder / species / f"corner-case1-step{step}.png"
                with Image.open(path) as image:
                    rgb = image.convert("RGB")
                    if rgb.size != (240, 160) or rgb.getcolors(15) is not None:
                        raise ValueError(f"Invalid capture: {path}")
                    pixels.append(rgb.tobytes())
                pair.append("data:image/png;base64," + base64.b64encode(path.read_bytes()).decode())
            frames.append(dict(pair=pair, changed=pixels[0] != pixels[1]))
        if frames[0]["changed"] or not any(frame["changed"] for frame in frames):
            raise ValueError(f"Check baseline and animation for {species}")
        data[species.title()] = frames
    return data


def story():
    if not (OUT / "mem90").is_dir():
        return ""
    panels = ["<h2>Encontros em PT-BR</h2><p>Estados preparados no mGBA · A última coluna simula um retorno.</p>"]
    for title, first in (("Violet · Entrevista", 2), ("Slateport · Museu Oceânico", 5)):
        panels.append(f"<h3>{title}</h3><section>")
        for label, case, step in (("Convite", first, 20), ("Aceite", first, 21), ("Retorno", first + 1, 22)):
            panels.append(picture(label, f"mem90/sea-case{case}-step{step}"))
        panels.append("</section>")
    return "".join(panels)


PAGE = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Curvas em Dewford</title>
<style>
body{margin:3% auto;max-width:1160px;background:#0c1721;color:#e8f3ff;font:17px system-ui;padding:0 3%}
p,figcaption{color:#77eacf}section{display:flex;gap:2%}figure{width:49%;margin:0}
img{width:100%;height:auto;image-rendering:pixelated;border-radius:8px;margin:10px 0}
button,select{color:inherit;background:#173044;border:1px solid #5984a2;border-radius:8px;
font:inherit;padding:9px;margin:3px}button:hover,button[aria-pressed=true]{color:#102130;background:#77eacf}
</style>
<h1>Curvas em Dewford</h1><p>G World · Etapas 89 e 90 · Capturas do mGBA</p>
<select aria-label="Espécie"></select> <button id="play">Reproduzir</button>
<section><figure><figcaption>Antes</figcaption><img alt="Antes"></figure>
<figure><figcaption>Depois</figcaption><img alt="Depois"></figure></section>
<div id="steps"></div><p id="info"></p>
Use as setas para comparar quadros. A reprodução lenta usa um quadro a cada dois capturados.
<script>
const data=DATA_JSON, picker=document.querySelector("select"), images=document.querySelectorAll("section:first-of-type img");
const play=document.querySelector("#play"), steps=document.querySelector("#steps");
let frame=3, timer=null;
for(const name of Object.keys(data))picker.add(new Option(name,name));
function show(i){
 frame=(i+8)%8;
 const item=data[picker.value][frame];
 images.forEach((img,k)=>img.src=item.pair[k]);
 Array.from(steps.children).forEach((b,k)=>b.setAttribute("aria-pressed",k===frame));
 document.querySelector("#info").textContent=picker.value+" · Quadro "+frame*2+
 (item.changed?" · Movimento alterado":" · Imagens iguais");
}
function pause(){clearInterval(timer);timer=null;play.textContent="Reproduzir"}
for(let i=0;i<8;i++){
 const b=document.createElement("button");b.textContent=i*2;
 b.onclick=()=>{pause();show(i)};steps.append(b);
}
play.onclick=()=>{if(timer)pause();else{timer=setInterval(()=>show(frame+1),240);play.textContent="Pausar"}};
picker.onchange=()=>show(frame);
document.onkeydown=e=>{
 if(e.target===picker||!["ArrowLeft","ArrowRight"].includes(e.key))return;
 pause();show(frame+(e.key==="ArrowRight"?1:-1));
};
show(frame);
</script>STORY_HTML</html>"""


if __name__ == "__main__":
    data = collect()
    (OUT / "galeria90.html").write_text(PAGE.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data)), encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
