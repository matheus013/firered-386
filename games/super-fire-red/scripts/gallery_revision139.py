"""Assemble local evidence for the modular UI checks."""
from pathlib import Path
import sys
from PIL import Image
from gallery_revision126 import GAME, picture
from gallery_revision138 import HEADER


def main():
    folder = Path(sys.argv[1])
    output = GAME / "output"
    parts = [HEADER.split("<h1>")[0].replace("138", "139"),
             "<h1>G World · Revisão 139</h1><p>Testes com entradas programadas. Apenas a Safari compara versões.</p>"]

    def pair(title, left, right, labels=("PT-BR", "English")):
        parts.append(f"<h2>{title}</h2><section>")
        for shot, caption in zip((left, right), labels):
            with Image.open(shot) as im:
                if max(hi-lo for lo,hi in im.convert("RGB").getextrema()) < 40:
                    raise ValueError(f"Empty capture {shot}")
            parts.append(picture(shot, caption))
        parts.append("</section>")

    for name, region in (("safari", "Johto"), ("hoenn", "Hoenn"), ("kanto", "Kanto")):
        root = Path(name+"-exit-ptbr")
        shot = root/"sea-case1-step39.png"
        if (folder/shot).read_bytes() == (folder/"after"/shot).read_bytes():
            raise ValueError(f"No change in {region}")
        pair("Safari de "+region+" · mGBA", folder/shot, folder/"after"/shot,
             ("Antes · SAIR", "Depois · ENCERRAR"))
        pair("Limite de passos · "+region, folder/"after"/root/"sea-case3-step99.png",
             folder/"after"/(name+"-exit")/"sea-case3-step139.png")
    for platform in ("gba", "windows", "linux"):
        root = output/"options-matrix"/platform
        for mode in ("0-0", "2-9"):
            def option(lang):
                prefix = "frames-" if platform == "gba" else lang+"/"
                return root/(prefix+lang+"-"+mode+".png")
            pair("Opções · "+platform, option("ptbr"), option("en"))
    for suite, cases in (("native-recovery", (("write-error","Erro de gravação"),("corruption","Recuperação"))),
                         ("native-rfu", (("focus","Mystery Gift"),("error","Adaptador ausente"),("back","Retorno")))):
        for case, label in cases:
            root = output/suite/"windows"
            pair(label+" · Windows", root/"ptbr"/(case+".png"), root/"en"/(case+".png"))
    for suffix, label in (("", "Abertura"), ("-page2", "Aviso"), ("-page3", "Orientação"), ("-again", "Retomada")):
        root = output/"native-union139"/"windows"
        pair("Sala de União · "+label, root/("union-rfu-ptbr"+suffix+".png"),
             root/("union-rfu-en"+suffix+".png"))
    for platform in ("gba", "windows", "linux"):
        root = output/"native-recovery"/platform
        for stage in ("previous", "continue"):
            pair("Recuperação · "+platform+" · "+stage, root/"ptbr"/(stage+".png"), root/"en"/(stage+".png"))
    html = "\n".join(parts)+"</html>"
    (folder/"galeria.html").write_text(html, encoding="utf8")
    print(html.count("<img "), "imagens")


if __name__ == "__main__":
    main()
