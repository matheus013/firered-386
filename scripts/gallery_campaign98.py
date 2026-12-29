"""Build an offline comparison from local mGBA screenshots."""
from gallery_campaign77 import OUT, picture

page = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Geografia · etapa 98</title>
<style>body{background:#101b27;color:#edf5ff;font:16px system-ui;margin:3% auto;width:94%;max-width:1050px}
section{display:flex;gap:2%}figure{margin:0;width:49%}img{display:block;width:100%;height:auto;image-rendering:pixelated}
figcaption{color:#74ead1;padding-bottom:.6rem}h2{margin-top:2em}</style>
<h1>G World · Geografia · etapa 98</h1><p>Capturas do mGBA em estados preparados. À esquerda, o acesso na versão anterior. À direita, o destino alcançado na versão nova. Os enquadramentos mudam ao entrar.</p>"""]


def pair(title, left, right, labels=("Antes", "Depois")):
    page.append(f"<h2>{title}</h2><section>" + picture(labels[0], left)
                + picture(labels[1], right) + "</section>")


areas = [
    "National Park",
    "Porto de Olivine",
    "Centro de Dewford · 2F",
    "New Mauville",
    "Navio abandonado",
    "Meteor Falls",
    "Mirage Tower",
    "Mt. Pyre",
    "Terra Cave",
    "Shoal Cave",
    "Ecruteak · lobby",
    "Passagem para Kanto",
]
for i, title in enumerate(areas):
    pair(title, f"geo100/b{i}", f"geo100/a{i}", ("Antes · acesso", "Depois · destino"))
pair("Lake of Rage · variantes", "lake98before", "lake98", ("Lago cheio", "Maré baixa"))
(OUT / "galeria98.html").write_text("\n".join(page) + "</html>", encoding="utf-8")
