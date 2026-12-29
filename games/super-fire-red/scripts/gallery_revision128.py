"""Offline report for the recorded Windows controller session and desktop probes."""
import argparse
import json
from pathlib import Path
import subprocess

from gallery_revision126 import GAME, picture, text_card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--base', default='f7b2e16a')
    args = parser.parse_args()
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Batalha no PC</title><style>
body{font:17px/1.5 system-ui;color:#eaf3fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}small,figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure,article{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Batalha no PC</h1>
<a href="#controle">Controle físico</a> · <a href="#telas">Telas bilíngues</a> · <a href="#texto">12 mensagens</a>
<h2>Antes e depois · Windows</h2>
<p>Mesmo encontro instrumentado nos builds 126 e 128. Pressionar A em Lutar abre os golpes.</p>"""]
    for menu, caption in [('actions','Ações'), ('moves','Golpes')]:
        parts.append('<section>' + ''.join(
            picture(GAME / 'output/native-wild' / stage / 'windows' / (menu + '.png'), caption + ' · ' + title)
            for stage, title in [('before','Antes'),('after','Depois')]) + '</section>')
    parts.append('<h2>Equipe · Windows</h2><p>Mesmo save, mesma sequência de botões. A janela tem 128 pixels de largura.</p><section>')
    for stage, title in [('before','Antes · build 127'),('after','Depois · build 129')]:
        parts.append(picture(args.folder / f'party-{stage}.png', title))
    parts.append('</section>')
    parts.append('<h2 id="controle">Controle físico · Windows</h2><p>Build 127 com a correção do menu e uma cópia do save. Capturas da sessão antes da revisão das 12 mensagens.</p><section>')
    for i,title in [(26,'Ações'),(27,'Golpes'),(28,'Mensagem com prefixo traduzido'),
                    (30,'Fuga'),(31,'Volta à rota'),(32,'Centro Pokémon'),
                    (3,'Continuar'),(6,'Diário'),(14,'Ajuda'),(18,'Dados do Pokémon'),
                    (20,'Equipe'),(60,'Laboratório de Pallet'), (82,'Pokédex'), (84,'Menu principal'),
                    (99,'Vine Whip'), (108,'Nível 6'), (118,'Novo golpe disponível'),
                    (141,'Bolsa no tutorial'), (142,'Tutorial de captura'), (143,'Fim do tutorial')]:
        parts.append(picture(args.folder / f'pad-{i:03}.png', title))
    parts.append('</section><h2 id="telas">Inglês e português · Windows</h2><p>Testes automatizados. O Hall mostra a transição de entrada.</p>')
    for screen, title in [('help','Ajuda'), ('tv','Teachy TV'), ('hall','Hall da Fama')]:
        parts.append('<section>' + ''.join(
            picture(GAME / 'output/native-encounters/windows' / f'ui-{screen}-{lang}-base.png', title + ' · ' + lang.upper())
            for lang in ('en','ptbr')) + '</section>')
    parts.append('<h2 id="texto">Mensagens de batalha</h2><p>Comparação do catálogo, com os marcadores de nomes preservados. A largura final depende do nome.</p>')
    rel = 'hack-data/localization/battle_reviewed_ptbr.json'
    before = json.loads(subprocess.check_output(['git','show',f'{args.base}:games/super-fire-red/{rel}'],cwd=GAME))
    after = json.loads((GAME / rel).read_text(encoding='utf8'))
    for key, value in after.items():
        if before[key] != value:
            parts.append('<section>' + text_card(before[key],'Antes') + text_card(value,'Depois') +
                         '</section><details><summary>Original em inglês</summary>' + text_card(key,'EN') + '</details>')
    (args.folder / 'galeria.html').write_text('\n'.join(parts) + '</html>', encoding='utf8')


if __name__ == '__main__':
    main()
