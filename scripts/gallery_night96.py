"""Build a standalone local review of the six overnight stages."""
from importlib import import_module
import json

from gallery_campaign90 import OUT, PAGE, collect


def main():
    frames = {}
    chapters = []
    changed = 0
    for stage in range(96, 90, -1):
        module = import_module(f"gallery_campaign{stage}")
        batch = collect(module.SPECIES, (f"before{stage}", f"after{stage}"))
        for name, sequence in batch.items():
            label = name.replace("Ho_Oh", "Ho-Oh")
            if label in frames:
                raise ValueError(f"Repeated species {label}")
            frames[label] = sequence
            changed += sum(item["changed"] for item in sequence)
        chapter = module.story()
        title = chapter.split("</h2>", 1)[0].removeprefix("<h2>")
        chapters.append(f"<details><summary>{stage} · {title}</summary>{chapter}</details>")
    page = PAGE.replace("Etapas 89 e 90", "Etapas 91 a 96")
    page = page.replace("</style>", """details{margin:1em 0;padding:1em;background:#142639;border-radius:8px}
summary{cursor:pointer;color:#77eacf}summary:hover{color:white}</style>""")
    page = page.replace("DATA_JSON", json.dumps(dict(sorted(frames.items()))))
    page = page.replace("STORY_HTML", "<h2>História por etapa</h2>" + "".join(chapters))
    page = page.replace("<h1>Curvas em Dewford</h1>",
                        f"<h1>G World · {len(frames)} acompanhantes</h1>"
                        "<p>Cada comparação mostra a mudança da espécie na sua etapa. "
                        "Abra os capítulos abaixo para ler os diálogos.</p>")
    (OUT / "galeria91-96.html").write_text(page, encoding="utf8")
    print(len(frames), "species,", changed, "changed pairs")


if __name__ == "__main__":
    main()
