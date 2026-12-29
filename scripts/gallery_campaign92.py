"""Gait and story comparisons for stage 92 using local mGBA captures."""
import json

from gallery_campaign77 import OUT, picture
from gallery_campaign90 import PAGE, collect

SPECIES = ('lugia', 'ho_oh', 'dragonite', 'salamence',
           'horsea', 'seadra', 'kingdra', 'gyarados', 'milotic', 'kyogre', 'magikarp', 'feebas', 'carvanha', 'sharpedo')


def story():
    panels = ["<h2>Sinais de rádio em Johto e Hoenn</h2><p>Estados preparados em PT-BR no mGBA</p>"]
    for title, pairs in (
        ("Rádio de Goldenrod", [("Outra tentativa", 11, 21), ("Acerto", 12, 21)]),
        ("Centro Espacial de Mossdeep", [("Orientação", 13, 21), ("Transmissão", 14, 21)]),
    ):
        panels.append(f"<h3>{title}</h3><section>")
        for label, case, step in pairs:
            panels.append(picture(label, f"mem92/sea-case{case}-step{step}"))
        panels.append("</section>")
    return "".join(panels)


if __name__ == "__main__":
    data = collect(SPECIES, ("before92", "after92"))
    data = {name.replace("Ho_Oh", "Ho-Oh"): frames for name, frames in data.items()}
    page = PAGE.replace("Etapas 89 e 90", "Etapas 91 e 92")
    page = page.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data))
    (OUT / "galeria92.html").write_text(page, encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
