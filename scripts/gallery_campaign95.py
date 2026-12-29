"""Gait and story comparisons for stage 95 using local mGBA captures."""
import json

from gallery_campaign77 import OUT, picture
from gallery_campaign90 import PAGE, collect

SPECIES = ('vulpix', 'ninetales', 'skitty', 'delcatty', 'krabby', 'kingler', 'corphish', 'crawdaunt', 'shuckle',
           'roselia', 'tangela', 'tyrogue', 'hitmonlee', 'hitmonchan', 'hitmontop', 'makuhita', 'hariyama')


def story():
    panels = ["<h2>Farol de Olivine e Monte Chimney</h2><p>Estados preparados em PT-BR no mGBA</p>"]
    for title, pairs in (
        ("Olivine · Busca pelas ervas", [("Luneta", 31), ("Caminho", 32)]),
        ("Olivine · Retorno com o remédio", [("Luneta", 33), ("Caminho", 34)]),
        ("Monte Chimney · Simulador", [("Vermelha", 35), ("Azul", 36)]),
        ("Monte Chimney · Após o resgate", [("Pressão", 37), ("Equipe Magma", 38)]),
    ):
        panels.append(f"<h3>{title}</h3>")
        for page, step in enumerate((21, 23), start=1):
            panels.append("<section>")
            for label, case in pairs:
                panels.append(picture(f"{label} · {page}/2", f"mem95/sea-case{case}-step{step}"))
            panels.append("</section>")
        if pairs[1][1] == 36:
            panels.append("<section>" + picture("Azul · continuação", "mem95/sea-case36-step24") + "</section>")
    return "".join(panels)


if __name__ == "__main__":
    data = collect(SPECIES, ("before95", "after95"))
    page = PAGE.replace("Etapas 89 e 90", "Etapas 94 e 95")
    page = page.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data))
    (OUT / "galeria95.html").write_text(page, encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
