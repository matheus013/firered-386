"""Render a self-contained review and reject stale or empty evidence."""
import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageChops
from gallery_revision126 import GAME, picture, text_card
from test_native_dex import digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    root = GAME / 'output'
    parts = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Revisão 131</title><style>
body{font:17px/1.5 system-ui;color:#eaf3fc;background:#0b1420;max-width:1200px;margin:auto;padding:3vw}
h2{margin-top:2em}small,figcaption,a{color:#68e4c9;font-size:1rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
figure,article{background:#15263a;padding:14px;margin:0;border-radius:12px;overflow-wrap:anywhere}
img{width:100%;margin-top:12px}summary{cursor:pointer;color:#a8b9cd}
@media(max-width:700px){section{grid-template-columns:1fr}}</style>
<h1>G World · Revisão 131</h1>
<p>Windows · Batalhas e diálogos com entradas automatizadas. Os cenários usam cópias instrumentadas do jogo.</p>
<a href="#itens">Poção</a> · <a href="#historia">História</a> · <a href="#texto">Tradução</a>
<h2>Equipe · Antes e depois da troca</h2>"""]
    wild = root/'native-wild/after/windows'
    potion = root/'native-potion/windows'
    hints = root/'native-hints/windows'
    for platform in ('windows','linux'):
        ext = '.exe' if platform == 'windows' else ''
        sha = digest(root/'pc'/platform/('pokemon-g-world'+ext))
        for probe in ('native-wild/after/PLAT/reserve/battle-probe', 'native-wild/after/PLAT/battle-probe',
                      'native-hints/PLAT/hints', 'native-potion/PLAT/en/potion-probe',
                      'native-potion/PLAT/ptbr/potion-probe'):
            binary = root/(probe.replace('PLAT',platform)+ext)
            if json.loads(binary.with_suffix('.json').read_text()) != [sha, digest(binary)]:
                raise ValueError(f'Build mismatch for {binary}')

    def pair(a,b,left,right):
        for path in (a,b):
            with Image.open(path) as img:
                if img.size != (1280,720) or img.convert('RGB').getcolors(12) is not None:
                    raise ValueError(path)
        parts.append('<section>'+picture(a,left)+picture(b,right)+'</section>')

    for stem, a,b,left,right in [
        ('reserve/', 'switch-select','switch-active','Antes · Escolha de Pikachu','Depois · Entrada em campo'),
        ('reserve/', 'already-active','already-active-return','Troca inválida','Retorno às ações'),
        ('','summary','summary-return','Resumo','Retorno com X'),
        ('','bag','bag-return','Bolsa vazia','Retorno com B')]:
        pair(wild/(stem+a+'.png'), wild/(stem+b+'.png'), left,right)
    parts.append('<h2 id="itens">Poção</h2><p>O teste registrou 140 → 160 HP e 2 → 1 unidades no caso de cura. Com HP cheio, as duas unidades permaneceram na Bolsa. Os cenários são independentes.</p>')
    for name in ('bag','refusal','healing'):
        pair(potion/'en'/(name+'.png'), potion/'ptbr'/(name+'.png'),'Inglês','Português')
    parts.append('<h2 id="historia">Pistas e revisitas</h2><p>Os testes começam diante dos NPCs com o estado da missão preparado. As imagens dos dois sistemas foram comparadas.</p>')
    for name, label in [('pallet-rest','Pallet · nome longo'),('ecruteak','Ecruteak'),
                        ('listener','New Mauville'),('high','Maré alta'),('low','Maré baixa'),
                        ('high-return','Retorno na maré alta'),('low-return','Retorno na maré baixa')]:
        parts.append('<h3>'+label+'</h3>')
        pair(hints/(name+'-en.png'), hints/(name+'-ptbr.png'),'Inglês','Português')
        if name in ('ecruteak','listener'):
            parts.append(picture(hints/(name+'-ptbr-page2.png'),'Português · continuação'))
    for path in hints.glob('*.png'):
        with Image.open(path) as a, Image.open(hints.parent/'linux'/path.name) as b:
            if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():
                raise ValueError(path.name)
    parts.append('<h2 id="texto">Mensagens de batalha</h2><p>Comparação do catálogo, com as quebras de linha previstas.</p>')
    rel = 'hack-data/localization/battle_reviewed_ptbr.json'
    before = json.loads(subprocess.check_output(['git','show',f'35ed08c9:games/super-fire-red/{rel}'],cwd=GAME))
    for key,value in json.loads((GAME/rel).read_text(encoding='utf8')).items():
        if before[key] != value:
            parts.append('<section>'+text_card(before[key],'Antes')+text_card(value,'Depois')+'</section>')
    (args.folder/'galeria.html').write_text('\n'.join(parts)+'</html>',encoding='utf8')


if __name__ == '__main__':
    main()
