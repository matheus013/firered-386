"""Build an offline comparison from local mGBA screenshots."""
from gallery_campaign77 import OUT, picture

page = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Histórias de Johto e Hoenn</title>
<style>body{background:#101b27;color:#edf5ff;font:16px system-ui;margin:3% auto;width:94%;max-width:1050px}
section{display:flex;gap:2%}figure{margin:0;width:49%}img{display:block;width:100%;height:auto;image-rendering:pixelated}
figcaption{color:#74ead1;padding-bottom:.6rem}h2{font-size:1.1rem}details{border-top:1px solid #476178;padding:1rem 0}summary{cursor:pointer;font-size:1.3rem;color:#74ead1}figure{font-size:.92rem}@media(max-width:590px){section{display:block}figure{width:100%;margin:.7em 0}}</style>
<h1>G World · Histórias de Johto e Hoenn</h1><p>Capturas do mGBA em estados preparados. Abra cada capítulo para comparar o mesmo local antes e depois dos eventos. A galeria contém spoilers.</p>"""]


def pair(title, left, right, labels=("Antes", "Depois")):
    page.append(f"<h2>{title}</h2><section>" + picture(labels[0], left)
                + picture(labels[1], right) + "</section>")


chapters = {0: "01 · O sinal de Olivine", 4: "02 · O sino falso", 7: "03 · O pedido de socorro",
            13: "04 · A Câmara Selada", 16: "05 · As duas regiões no rádio"}
scenes = [
    ["Olivine · alerta no porto","aqua101before/sea-case1-step20","aqua101pt/sea-case1-step20"],
    ["A pista da cabine","aqua101before/sea-case2-step20","aqua101pt/sea-case2-step20"],
    ["O passageiro do espelho","aqua101before/sea-case3-step20","aqua101pt/sea-case3-step20"],
    ["A decisão do capitão","aqua101before/sea-case4-step20","aqua101pt/sea-case4-step20"],
    ["Meteor Falls · Steven","events101/4-1","events101/4-2"],
    ["Mirage Tower · cinzas","events101/5-1","events101/5-2"],
    ["Mt. Pyre · o sino","events101/6-1","events101/6-2"],
    ["Usina de New Mauville","events101/7-1","events101/7-2"],
    ["A cabine do navio abandonado","events101/8-1","events101/8-2"],
    ["Shoal Cave · maré alta","events101/9-1","events101/9-2"],
    ["Terra Cave","events101/10-1","events101/10-2"],
    ["Marine Cave","events101/11-1","events101/11-2"],
    ["O sinal de socorro","events101/12-1","events101/12-2"],
    ["O fóssil da Rota 105","events101/13-1","events101/13-2"],
    ["Câmara Selada · pesquisa","events101/14-1","events101/14-2"],
    ["O acorde das três pedras","events101/15-1","events101/15-2"],
    ["Orientação nos Centros de Hoenn","events101/16-1","events101/16-2"],
    ["Mt. Silver · pedido de socorro","events101/17-1","events101/17-2"],
    ["Goldenrod · notícia da encosta","events101/18-1","events101/18-2"],
    ["A recompensa regional","events101/19-1","events101/19-2"],
    ["A reprise do programa","events101/20-1","events101/20-2"],
]
for i, (title, left, right) in enumerate(scenes):
    if i in chapters:
        if i:
            page.append("</details>")
        page.append(f"<details open><summary>{chapters[i]}</summary>")
    pair(title, left, right)
page.append("</details></html>")
(OUT / "galeria101.html").write_text("\n".join(page), encoding="utf-8")
