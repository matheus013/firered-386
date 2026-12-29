"""Offline before/after gallery from local mGBA runs; no screenshots in Git."""
from pathlib import Path
import base64
from PIL import Image

root=Path(__file__).resolve().parents[3]/'output/ui117'
def shot(path, label):
    p=root/path
    with Image.open(p) as im:
        assert im.size==(240,160) and len(im.convert('RGB').getcolors(65536))>12, p
    return f'<figure><figcaption>{label}</figcaption><img width="240" height="160" src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}" alt="{label}"></figure>'

parts=['''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Treino e raids</title><style>
body{margin:auto;padding:3vw 4vw 6vw;max-width:1100px;background:#0a1523;color:#edf5ff;font:17px/1.5 system-ui}
h1{font-size:clamp(28px,5vw,56px);margin:12px 0;line-height:1.05}p{color:#c0d1e0;max-width:80ch}
figcaption,a,small{color:#6fe3ce;font-weight:bold}a{display:inline-block;margin-right:24px}
h2{margin:36px 0 6px;border-top:1px solid #30435c;padding-top:22px}
section{display:grid;grid-template-columns:1fr 1fr;gap:18px}figure{margin:0;min-width:0}
img{width:100%;height:auto;image-rendering:pixelated;margin-top:8px;border-radius:8px}
@media(max-width:660px){section{grid-template-columns:1fr}}
</style><body><small>POKÉMON G WORLD · GBA · 240 × 160</small>
<h1>Do cientista ao PC</h1>
<p>Comparação em português no mGBA. O teste começa no Centro de Viridian com equipe e bolsa preparadas. As telas foram abertas pelos comandos do jogo. As posições do treinador mudam porque o atendimento passou para o terminal.</p>
<nav><a href="#pc">Acesso</a><a href="#ivs">IVs</a><a href="#caps">Cápsulas</a><a href="#loot">Raids</a></nav>''']
def pair(anchor,title,detail,left,right):
    parts.append(f'<h2 id="{anchor}">{title}</h2><p>{detail}</p><section>'+shot(*left)+shot(*right)+'</section>')
def old(key): return f'before/coach-{key}.png'
def new(key): return f'hardcore-ptbr/coach-{key}.png'
for key,title,detail in [
 ('field','Centro Pokémon','A estação de treino fica no computador, à direita da enfermeira.'),
 ('selected','Opções de treino','A quarta opção agora permite alternar habilidades comuns. B volta à equipe.'),
 ('confirm','EVs e custo','252 EVs de HP custam três kits de raid. O saldo aparece à direita.'),
 ('ivs','IV de nascimento','O cabeçalho mostra o valor natural. O treino muda o atributo efetivo. L restaura a base.'),
]:
    pair(key,title,detail,(old(key),'Antes · cientista'),(new(key),'Depois · PC'))
pair('pc','Acesso pelo PC','A terceira opção do menu abre a equipe.',(new('pc-training'),'Treino de raid'),(new('party'),'Seleção do parceiro'))
pair('caps','Tampa e cápsula','A tampa dourada cobre múltiplos atributos. A cápsula alterna as habilidades de Rattata.',(new('gold-cap'),'Custo em tampas'),(new('ability-dual'),'Prévia de habilidade'))
pair('loot','Recompensas de raid','Combates de contrato com encontro preparado nas três regiões. O jogo entrega um item após vencer.',('sea-case2-step84.png','Hoenn · Rota 121'),('sea-case6-step84.png','Kanto · Rota 1'))
parts.append('</body></html>')
(root/'galeria.html').write_text(''.join(parts),encoding='utf8')
print('PASS 14 mGBA captures')
