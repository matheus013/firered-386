"""Build the offline #72 report from a baseline commit, native probes and pad captures."""
import argparse
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import subprocess

GAME = Path(__file__).resolve().parents[1]


def picture(path, title):
    data = b64encode(path.read_bytes()).decode()
    return f'<figure><figcaption>{escape(title)}</figcaption><img alt="{escape(title)}" src="data:image/png;base64,{data}"></figure>'


def text_card(value, title):
    body = escape(value).replace(r'\p', '<br><br>').replace('\n', '<br>')
    return f'<article><small>{title}</small><p>{body}</p></article>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--base', default='35d75067')
    args = parser.parse_args()
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 127</title><style>
body{font:17px/1.5 system-ui;color:#eaf3fc;background:#0b1420;max-width:1140px;margin:auto;padding:3vw}
h2{margin-top:2em}small,figcaption{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure,article{background:#15263a;padding:16px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Revisão 127</h1>
<h2>Batalha · Windows</h2><p>Mesmo encontro de teste em dois builds nativos. A opção Lutar abre a lista de golpes.</p>"""]
    for menu, caption in [('actions','Ações'), ('moves','Golpes')]:
        parts.append('<section>' + ''.join(
            picture(GAME / 'output/native-wild' / stage / 'windows' / (menu + '.png'), caption + ' · ' + title)
            for stage, title in [('before','Antes'),('after','Depois')]) + '</section>')
    parts += ["""
<h2>Controle físico · Windows</h2><p>Perfil temporário da versão anterior à revisão de texto. Capturas da janela durante a navegação. A velocidade selecionada não mede o desempenho.</p>"""]
    for a, b in [(('035','Antes · 1×'),('036','Depois · 5×')),
                 (('070','Rival · Charmander'),('080','Bulbasaur · Tackle')),
                 (('098','Antes · Menu em inglês'),('100','Depois · Menu em português')),
                 (('101','Confirmação'),('103','Jogo salvo em perfil temporário'))]:
        parts.append('<section>' + ''.join(picture(args.folder / f'pad-{n}.png', t) for n,t in (a,b)) + '</section>')
    parts.append('<h2>Treinamento · PC nativo</h2><p>Mesmo cenário instrumentado em inglês e português. Entradas automatizadas.</p>')
    for platform in ('windows','linux'):
        folder = GAME / 'output/native-training' / platform
        parts.append(f'<h3>{platform.title()}</h3><section>' + ''.join(
            picture(folder / f'hardcore-{lang}.png', lang.upper()) for lang in ('en','ptbr')) + '</section>')
    parts.append('<h2>Revisão de texto · PT-BR</h2><p>Comparação do catálogo. A quebra de linha na janela do jogo pode variar.</p>')
    count = 0
    for domain,title in [('misc','Creche, família e recompensas'), ('overrides','Pergunta de batalha'),('help','Ajuda do PC e menu')]:
        name = 'ptbr_overrides' if domain == 'overrides' else f'review_{domain}107'
        rel = f'hack-data/localization/{name}.json'
        before = json.loads(subprocess.check_output(['git','show',f'{args.base}:games/super-fire-red/{rel}'],cwd=GAME))
        after = json.loads((GAME / rel).read_text(encoding='utf8'))
        parts.append(f'<h3>{title}</h3>')
        for key, value in after.items():
            if before[key] != value:
                count += 1
                parts.append('<section>' + text_card(before[key],'Antes') + text_card(value,'Depois') +
                             '</section><details><summary>Original em inglês</summary>' + text_card(key,'EN') + '</details>')
    if count != 14:
        raise ValueError(f'Expected 14 text pairs, got {count}')
    (args.folder / 'galeria.html').write_text('\n'.join(parts) + '</html>', encoding='utf8')


if __name__ == '__main__':
    main()

