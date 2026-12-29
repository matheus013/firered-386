"""Create a self-contained page from local before/after mGBA runs."""
import sys
from pathlib import Path
from gallery_campaign105 import capture


def main(out):
    folder = out / 'compare106'
    page = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G World · Pokédex e Safari</title>
<style>
body{max-width:1120px;margin:auto;padding:3vw;background:#0c1721;color:#eff6ff;font:17px system-ui}
small,figcaption,a{color:#6ce5ca}h2{margin-top:1.7em}
section{display:grid;grid-template-columns:1fr 1fr;gap:2vw}
figure{margin:0}img{width:100%;image-rendering:pixelated;display:block;margin-top:.6em}
@media(max-width:680px){section{grid-template-columns:1fr;gap:1em}}</style>
<small>POKÉMON G WORLD · ETAPA 106</small><h1>Pokédex em português</h1>
<p>Registro no mGBA, com os mesmos quatro Pokémon nas duas versões. Confira a categoria, as unidades e as margens da descrição.</p>"""

    def pair(title, labels, images):
        rows = [f"<h2>{title}</h2><section>"]
        for label, data in zip(labels, images):
            rows.append(f'<figure><figcaption>{label}</figcaption><img alt="{title} · {label}" src="{data}"></figure>')
        return "".join(rows) + "</section>"

    for i, species in enumerate(("Meowth", "Azumarill", "Snorlax", "Pikachu")):
        before, after = [capture(folder, f'{prefix}{i}') for prefix in ('pre', 'post')]
        if before == after:
            raise ValueError(f"No visible change for {species}")
        if capture(folder, f'pre{i+4}') != capture(folder, f'post{i+4}'):
            raise ValueError(f"Check English regression for {species}")
        page += pair(species, ("Antes · 105", "Depois · 106"), (before, after))
    page += "<p>Os quatro registros em inglês permaneceram idênticos.</p>"
    page += pair("Safari de Kanto · sequência do teste", ("Entrada", "Captura"),
                 [capture(out / "safari106", f"sea-case1-step{i}") for i in (20, 51)])
    (out / "galeria106.html").write_text(page + "</html>", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
