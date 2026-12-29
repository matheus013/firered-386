"""Offline bilingual gallery for the issue 71 regression suite."""
import argparse
from pathlib import Path
from PIL import ImageChops
from gallery_campaign107 import pair, visual


def main(root, pc):
    page = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G World · Interfaces 109</title>
<style>
body{background:#0b1523;color:#f2f7ff;font:17px/1.5 system-ui;max-width:1160px;padding:3vw;margin:auto}
h1{font-size:clamp(32px,5vw,56px);line-height:1.1}h2{margin-bottom:0}
a,small,figcaption{color:#6ce6c7}p{color:#c6d6e8;margin:6px 0 18px}
article{border-top:1px solid #34475d;padding:8px 0 30px}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
figure{margin:0}img{width:100%;image-rendering:pixelated;margin-top:7px}
@media(max-width:680px){section{grid-template-columns:1fr}}
</style><small>POKÉMON G WORLD · 109</small><h1>Interfaces em português</h1>
<p><a href="#gba">GBA</a> · <a href="#idiomas">Idiomas</a> · <a href="#pc">PC nativo</a></p>
<h2 id="gba">Antes e depois · mGBA</h2>
<p>Mesmos cenários preparados em 240 × 160. A versão em inglês foi comparada pixel a pixel.</p>"""
    old, new = root/"before", root/"help-chat"
    for screen, title, note in [
        ("card-0","Cartão de treinador","Título, identificação, nome e insígnias."),
        ("storage-0","Armazenamento","Cabeçalhos localizados. O nome padrão acompanha o idioma."),
        ("name-0","Teclado","Comandos de troca de letras e exclusão."),
        ("chat-1","Easy Chat","Modo, grupo, apagar e voltar nos botões laterais."),
        ("chat-0","Perfil","A instrução cabe em duas linhas. A palavra de 12 caracteres foi mantida."),
        ("slots-0","Cassino","Saldo e ganho no painel de fichas.")]:
        key, frame = screen.split("-")
        en = f"{key}-en-{frame}.png"
        if ImageChops.difference(visual(old/en),visual(new/en)).getbbox():
            raise ValueError("English changed " + en)
        pt = f"{key}-ptbr-{frame}.png"
        page += pair(title,old/pt,new/pt,note)
    page += '<h1 id="idiomas">Idiomas na versão atual</h1>'
    for key,title in [("mail","Correio"),("offline","Retorno sem parceiro de link")]:
        page += pair(title,new/f"{key}-en-0.png",new/f"{key}-ptbr-0.png",
                     "Teste isolado com dados preparados.",("English","PT-BR"))
    page += '<h1 id="pc">Filtro 4× no PC nativo</h1><p>Imagens de 1280 × 720. O fator indica o filtro interno.</p>'
    for system in ("windows","linux"):
        folder = pc/system
        for name in ("card","chat","storage","name","mail","slots","offline"):
            for lang in ("en","ptbr"):
                for mode in ("base","filter"):
                    visual(folder/f"ui-{name}-{lang}-{mode}.png")
        for name,title in [("card","Cartão"),("chat","Perfil"),("storage","Caixas")]:
            page += pair(f"{system.title()} · {title}",folder/f"ui-{name}-ptbr-base.png",
                         folder/f"ui-{name}-ptbr-filter.png","Mesmo estado em PT-BR.",("Sem filtro","4×"))
    (root/"galeria109.html").write_text(page+"</html>",encoding="utf-8")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("captures",type=Path)
    args.add_argument("--native",type=Path,default=Path(__file__).resolve().parents[1]/"output/native-encounters")
    options = args.parse_args()
    main(options.captures,options.native)
