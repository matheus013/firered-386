"""Build the offline comparison from local mGBA PNG captures."""
import base64
import sys
from pathlib import Path

from PIL import Image

PAIRS = [
    ("Ficha de um Alpha", "pre", "ui3"),
    ("Raid lendária", "raidpre", "raidpost"),
    ("Safari de Johto", "jopre", "jopost"),
    ("Safari de Kanto", "fupre", "fupost"),
    ("Ecruteak", "clue1pre", "clue1post"),
    ("Nova Mauville", "clue2pre", "clue2post"),
    ("Pescador e farol", "clue6pre", "clue6post"),
    ("Sr. Pokémon", "clue10pre", "clue10post"),
    ("Fita de esforço", "clue15pre", "clue15bpost"),
    ("Contrato • Hoenn → Johto", "new1", "new13"),
    ("Contrato • Johto → Kanto", "new13", "new14"),
]


def capture(folder, name):
    path = folder / (name + ".png")
    with Image.open(path) as im:
        if im.size != (240, 160) or im.convert("RGB").getcolors(15) is not None:
            raise ValueError(path)
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def main(folder, target):
    page = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World • 105</title><style>
body{background:#0d1724;color:#eff6ff;font:17px system-ui;max-width:1100px;margin:auto;padding:3vw}
h2,figcaption{color:#69e6c2}section{display:grid;grid-template-columns:1fr 1fr;gap:2vw}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin-top:.5em}
@media(max-width:650px){section{grid-template-columns:1fr}}</style>
<h1>G World · Etapa 105</h1><p>Capturas do mGBA em PT-BR · Cenários de teste isolados</p>"""
    for title, left, right in PAIRS:
        images = [capture(folder, name) for name in (left, right)]
        if images[0] == images[1]:
            raise ValueError(title)
        labels = ("Antes", "Depois")
        if title.startswith("Contrato"):
            labels = ("Destino atual", "Após receber o prêmio")
        page += f"<h2>{title}</h2><section>"
        for label, source in zip(labels, images):
            page += f'<figure><figcaption>{label}</figcaption><img alt="{title} • {label}" src="{source}"></figure>'
        page += "</section>"
    target.write_text(page + "</html>", encoding="utf-8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
