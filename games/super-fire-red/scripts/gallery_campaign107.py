"""Offline comparisons. Inputs are real emulator and native fixture captures."""
import base64
import html
import sys
from pathlib import Path

from PIL import Image, ImageChops


def visual(path):
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.convert("L").getextrema()[1] - rgb.convert("L").getextrema()[0] < 32 or rgb.width < 240 or rgb.height < 160:
            raise ValueError(f"Blank or undersized capture: {path}")
        return rgb


def pair(title, left, right, note, labels=("Antes", "Depois")):
    a, b = visual(left), visual(right)
    if a.size != b.size or not ImageChops.difference(a, b).getbbox():
        raise ValueError(f"Check comparison {title}")
    body = f"<article><h2>{title}</h2><p>{note}</p><section>"
    for label, path in zip(labels, (left, right)):
        encoded = base64.b64encode(path.read_bytes()).decode()
        body += f'<figure><figcaption>{label}</figcaption><img alt="{html.escape(title)} · {label}" src="data:image/png;base64,{encoded}"></figure>'
    return body + "</section></article>"


def main(root):
    old, new, guard = root / "compare106", root / "compare107", root / "guard107"
    page = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G World • Etapa 107</title>
<style>
body{color:#edf6ff;background:#0a1320;font:17px/1.5 system-ui;max-width:1160px;padding:3vw;margin:auto}
small,figcaption,a{color:#68e6c7}h1,h2{line-height:1.2;margin-bottom:8px}p{color:#bdcee3;margin:8px 0 18px}
article{border-top:1px solid #294158;padding:12px 0 32px}section{display:grid;grid-template-columns:1fr 1fr;gap:2vw}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin-top:8px}
@media(max-width:680px){section{grid-template-columns:1fr;gap:18px}}
</style><small>POKÉMON G WORLD · ETAPA 107</small><h1>Hordas e Pokédex</h1>
<p>Capturas de testes com cenários preparados. Compare o tempo de leitura, o estoque de bolas e os títulos de habitat.</p>"""
    for i, suffix in enumerate(("", "2")):
        page += pair(f"Guarda {i+1} · mochila no GBA", guard / f"pre{suffix}.png", new / f"guard{30+i}.png",
                     "A mensagem continua visível até apertar A ou B. O estoque permanece em cinco bolas.")
    page += pair("Confirmação do Hardcore · GBA", new / "hardpre.png", new / "hardpost.png",
                 "O comando no topo agora corresponde à confirmação da escolha.")
    for i, name in enumerate(("Meowth", "Azumarill", "Snorlax", "Pikachu")):
        en = f"post{i+4}.png"
        if ImageChops.difference(visual(old / en), visual(new / en)).getbbox():
            raise ValueError(f"English regression: {name}")
        page += pair(f"{name} · Pokédex no GBA", old / f"post{i}.png", new / f"post{i}.png",
                     "O nome do habitat foi revisto em português. A captura em inglês permaneceu idêntica.")
    page += pair("Pokédex · PC nativo Linux", new / "linuxpre.png", new / "linuxpost.png",
                 "Tela de registro em um executável instrumentado, sem emulação.")
    for platform in ("linux", "windows"):
        page += pair(f"Idiomas · PC nativo {platform.title()}", new / f"{platform}en.png", new / f"{platform}post.png",
                     "Mesmo cenário na build atual.", ("English", "PT-BR"))
    (root / "galeria107.html").write_text(page + "</html>", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
