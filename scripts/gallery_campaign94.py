"""Gait and story comparisons for stage 94 using local mGBA captures."""
import json

from gallery_campaign77 import OUT, picture
from gallery_campaign90 import PAGE, collect

SPECIES = ('magnemite', 'magneton', 'gastly', 'haunter', 'mew', 'celebi', 'jirachi',
           'zubat', 'golbat', 'crobat', 'wingull', 'yanma', 'volbeat', 'illumise')


def story():
    panels = ["<h2>A volta da rádio e a carta recuperada</h2><p>Estados preparados em PT-BR no mGBA</p>"]
    for title, pairs in (
        ("Goldenrod · Antes da captura", [("Estúdio", 23), ("Boletim", 24)]),
        ("Goldenrod · Após a captura", [("Estúdio", 25), ("Boletim", 26)]),
        ("Slateport · Carta recuperada", [("Pista", 27), ("Cratera", 28)]),
        ("Slateport · Após o pesquisador", [("Pista", 29), ("Próximo destino", 30)]),
    ):
        panels.append(f"<h3>{title}</h3>")
        for page, step in enumerate((21, 23), start=1):
            panels.append("<section>")
            for label, case in pairs:
                panels.append(picture(f"{label} · {page}/2", f"mem94/sea-case{case}-step{step}"))
            panels.append("</section>")
    return "".join(panels)


if __name__ == "__main__":
    data = collect(SPECIES, ("before94", "after94"))
    page = PAGE.replace("Etapas 89 e 90", "Etapas 93 e 94")
    page = page.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data))
    (OUT / "galeria94.html").write_text(page, encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
