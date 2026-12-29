"""Gait and story comparisons for stage 93 using local mGBA captures."""
import json

from gallery_campaign77 import OUT, picture
from gallery_campaign90 import PAGE, collect

SPECIES = ('ditto', 'grimer', 'muk', 'gulpin', 'swalot', 'snorunt',
           'elekid', 'magby', 'ralts', 'spheal', 'sealeo', 'walrein', 'pineco', 'forretress')


def story():
    panels = ["<h2>Invasão da rádio e espiões no porto</h2><p>Estados preparados em PT-BR no mGBA</p>"]
    for title, pairs in (
        ("Goldenrod · Antes de enfrentar o vigia", [("Caminho", 15, 21), ("Escuta", 16, 21)]),
        ("Goldenrod · Após o vigia", [("Caminho", 17, 21), ("Escuta", 18, 21)]),
        ("Slateport · Primeiro espião", [("Estaleiro", 19, 21), ("Descrição", 20, 21)]),
        ("Slateport · Segundo espião", [("Estaleiro", 21, 21), ("Descrição", 22, 21)]),
    ):
        panels.append(f"<h3>{title}</h3><section>")
        for label, case, step in pairs:
            panels.append(picture(label, f"mem93/sea-case{case}-step{step}"))
        panels.append("</section>")
    return "".join(panels)


if __name__ == "__main__":
    data = collect(SPECIES, ("before93", "after93"))
    data = {name.replace("Ho_Oh", "Ho-Oh"): frames for name, frames in data.items()}
    page = PAGE.replace("Etapas 89 e 90", "Etapas 92 e 93")
    page = page.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data))
    (OUT / "galeria93.html").write_text(page, encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
