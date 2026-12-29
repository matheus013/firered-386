"""Build an offline comparison from the stage 130 native captures."""
import argparse
import json
from pathlib import Path
import subprocess
from PIL import Image

from gallery_revision126 import GAME, picture, text_card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    wild = GAME / 'output/native-wild/after/windows'
    potion = GAME / 'output/native-potion/windows'
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Bolsa e equipe</title><style>
body{font:17px/1.5 system-ui;color:#eaf3fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}small,figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure,article{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Bolsa e equipe</h1>
<p>Revisão 130 · Capturas do PC nativo com entradas automatizadas em batalhas de teste.</p>
<a href="#volta">Retorno</a> · <a href="#idiomas">EN e PT-BR</a> · <a href="#texto">Tradução</a>
<h2>Antes e depois · Equipe</h2><p>O texto agora combina com a opção Voltar.</p>"""]

    def pair(a, b, left, right):
        for path in (a, b):
            with Image.open(path) as img:
                if img.size != (1280,720) or img.convert('RGB').getcolors(12) is not None:
                    raise ValueError(path)
        parts.append('<section>' + picture(a,left) + picture(b,right) + '</section>')

    pair(args.folder/'before/party.png', wild/'party.png', 'Antes', 'Depois')
    parts.append('<h2 id="volta">Volta à batalha · Windows</h2>')
    for name, label in [('bag','Bolsa vazia'), ('party','Equipe'), ('summary','Resumo'),
                        ('reserve/already-active','Troca inválida com Pikachu na reserva')]:
        pair(wild/(name+'.png'), wild/(name+'-return.png'), label, 'Após voltar')
    parts.append('<h2 id="idiomas">Idiomas · Linux e Windows</h2>')
    for name in ('actions','moves','party','bag'):
        pair(GAME/'output/native-wild-en/after/linux'/(name+'.png'), GAME/'output/native-wild/after/linux'/(name+'.png'),
             'Linux · EN', 'Linux · PT-BR')
    for name in ('bag','refusal'):
        pair(potion/'en'/(name+'.png'), potion/'ptbr'/(name+'.png'), 'Windows · EN', 'Windows · PT-BR')
    parts.append('<h2 id="texto">Dez revisões de texto</h2><p>Comparação do catálogo com marcadores de nomes e quantidades. As capturas acima mostram os casos exercitados.</p>')
    rel = 'hack-data/localization/review_ui107.json'
    before = json.loads(subprocess.check_output(['git','show',f'e06e234c:games/super-fire-red/{rel}'],cwd=GAME))
    after = json.loads((GAME / rel).read_text(encoding='utf8'))
    for key, value in after.items():
        if before[key] != value:
            parts.append('<section>' + text_card(before[key],'Antes') + text_card(value,'Depois') +
                         '</section><details><summary>Original em inglês</summary>' + text_card(key,'EN') + '</details>')
    (args.folder / 'galeria.html').write_text('\n'.join(parts) + '</html>', encoding='utf8')


if __name__ == '__main__':
    main()
