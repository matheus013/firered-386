"""Build an offline comparison from local mGBA screenshots."""
from gallery_campaign77 import OUT, picture

page = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Ginásios e acessos</title>
<style>body{background:#101b27;color:#edf5ff;font:16px system-ui;margin:3% auto;width:94%;max-width:1050px}
section{display:flex;gap:2%}figure{margin:0;width:49%}img{display:block;width:100%;height:auto;image-rendering:pixelated}
figcaption{color:#74ead1;padding-bottom:.6rem}h2{margin-top:2em}</style>
<h1>G World · Ginásios e acessos</h1><p>Capturas do mGBA em estados preparados. Os testes de batalha usaram atributos reforçados.</p>"""]


def pair(title, left, right, labels=("Antes", "Depois")):
    page.append(f"<h2>{title}</h2><section>" + picture(labels[0], left)
                + picture(labels[1], right) + "</section>")


for i, city in enumerate(["Goldenrod", "Mahogany"], 1):
    pair(city, f"geo97/before{i}", f"geo97/after{i}")
for region, names in [
    ("johto", "Falkner Bugsy Whitney Morty Chuck Jasmine Pryce Clair"),
    ("hoenn", "Roxanne Brawly Wattson Flannery Norman Winona Tate/Liza Juan"),
]:
    for i, name in enumerate(names.split(), 1):
        shot = f"/sea-case{i}-step0"
        pair(region.title() + " · " + name, region + "97-before" + shot,
             region + "97-after" + shot)
pair("Trainer Hill · descida", "rooftop98", "arrival98", ("Terraço · pressione A", "Chegada no térreo"))
pair("Acessos liberados", "geo97/inside1", "geo97/inside2", ("Goldenrod", "Mahogany"))
pair("Destinos do ferry", "geo97/littleroot", "geo97/newbark", ("Hoenn", "Johto"))
(OUT / "galeria97.html").write_text("\n".join(page) + "</html>", encoding="utf-8")
