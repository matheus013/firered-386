"""Gait and story comparisons for stage 96 using local mGBA captures."""
import json

from gallery_campaign77 import OUT, picture
from gallery_campaign90 import PAGE, collect

SPECIES = ('groudon', 'regirock', 'regice', 'registeel', 'slaking', 'bagon', 'slakoth', 'anorith',
           'porygon', 'porygon2', 'mewtwo', 'deoxys', 'hoothoot', 'natu', 'pelipper', 'scizor', 'scyther', 'zangoose')


def story():
    panels = ["<h2>O primeiro barco e as marés de Lilycove</h2><p>Estados preparados em PT-BR no mGBA</p>"]
    for title, pairs in (
        ("Olivine · O primeiro barco", [("Sinais do cais", 39), ("Bilhete", 40)]),
        ("Lilycove · Registro recuperado", [("Memória", 41), ("Equipe Aqua", 42)]),
        ("Lilycove · Após o caixote", [("Memória", 43), ("Equipe Magma", 44)]),
    ):
        panels.append(f"<h3>{title}</h3>")
        for page, step in enumerate((21, 23), start=1):
            panels.append("<section>")
            for label, case in pairs:
                panels.append(picture(f"{label} · {page}/2", f"mem96/sea-case{case}-step{step}"))
            panels.append("</section>")
    return "".join(panels)


if __name__ == "__main__":
    data = collect(SPECIES, ("before96", "after96"))
    page = PAGE.replace("Etapas 89 e 90", "Etapas 95 e 96")
    page = page.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data))
    (OUT / "galeria96.html").write_text(page, encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
