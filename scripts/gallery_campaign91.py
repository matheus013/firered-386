"""Gait and story comparisons for stage 91 using local mGBA captures."""
import json

from gallery_campaign77 import OUT, picture
from gallery_campaign90 import PAGE, collect

SPECIES = ('ponyta', 'rapidash', 'stantler', 'girafarig', 'mareep', 'aipom', 'spinda', 'smeargle', 'plusle', 'minun',
           'growlithe', 'arcanine', 'absol', 'houndoom')


def story():
    panels = ["<h2>Depois da entrevista e da homenagem</h2><p>Estados preparados em PT-BR no mGBA</p>"]
    for title, pairs in (
        ("Lago da Fúria", [("Convite", 7, 22), ("Após a entrevista", 8, 22)]),
        ("Treino no estaleiro", [("Recusar o sinal", 9, 21), ("Seguir o sinal", 10, 21)]),
    ):
        panels.append(f"<h3>{title}</h3><section>")
        for label, case, step in pairs:
            panels.append(picture(label, f"mem91/sea-case{case}-step{step}"))
        panels.append("</section>")
    return "".join(panels)


if __name__ == "__main__":
    data = collect(SPECIES, ("before91", "after91"))
    page = PAGE.replace("Etapas 89 e 90", "Etapas 90 e 91")
    page = page.replace("STORY_HTML", story()).replace("DATA_JSON", json.dumps(data))
    (OUT / "galeria91.html").write_text(page, encoding="utf8")
    print(sum(f["changed"] for frames in data.values() for f in frames), "changed pairs")
