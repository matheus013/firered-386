"""Bundle local mGBA comparisons, trade captures and Linux LAN screenshots offline."""
from pathlib import Path
from PIL import Image,ImageChops
from io import BytesIO
from base64 import b64encode
root=Path(__file__).resolve().parents[3]/'output/ui111'
names=['Casa do avaliador de nomes','Item obtido em Slateport','Vitórias contra Pokémon selvagens','Capturas na região','Uma vitória e várias capturas','Várias vitórias e uma captura','Resumo de vitórias e capturas']
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>G World · Diário da aventura</title>
<style>
:root{color-scheme:dark;background:#0c1523;color:#f5f8ff;font:17px/1.55 system-ui}body{max-width:1120px;margin:auto;padding:3vw}small,figcaption,button{color:#6fe2bb;font-weight:650}
h1{font-size:clamp(32px,5vw,54px);line-height:1.05;margin:.5em 0}p{color:#c9d7ea}button{border:1px solid #507387;border-radius:8px;font:inherit;padding:8px 16px;background:#163044;cursor:pointer}article{border-top:1px solid #355168;margin:24px 0 32px}section{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin-top:6px}
.zoom .log img{aspect-ratio:240/48;object-fit:cover;object-position:bottom}
@media(max-width:700px){section{grid-template-columns:1fr}}
</style><body class="zoom"><small>POKÉMON G WORLD · ETAPA 111</small><h1>Diário da aventura</h1>
<p>Sete cenas com dados preparados no mGBA. As capturas usam a janela real do diário em 240 × 160. A área central fica vazia porque o teste isola o texto, sem carregar o mapa. A comparação abre ampliada no rodapé.</p>
<button onclick="this.textContent=document.body.classList.toggle('zoom')?'Mostrar tela inteira':'Ampliar rodapé'">Mostrar tela inteira</button>
"""
def imgs(a,b,labels):
 s='<section>'
 for f,cap in zip([a,b],labels):
  s+='<figure><figcaption>'+cap+'</figcaption><img alt="'+cap+'" src="data:image/png;base64,'+b64encode(f.read_bytes()).decode()+'"></figure>'
 return s+'</section>'
def diff(a,b):return ImageChops.difference(Image.open(a).convert('RGB'),Image.open(b).convert('RGB')).getbbox()
for n,title in enumerate(names):
 pt=[root/x/f'log{n}-ptbr-0.png' for x in ('before','after')]
 en=[root/x/f'log{n}-en-0.png' for x in ('before','after')]
 assert diff(*pt) and not diff(*en)
 html+='<article class="log"><h2>'+str(n+1)+'. '+title+'</h2>'+imgs(*pt,['Antes · PT-BR','Depois · PT-BR'])+'</article>'
for name in ('greeting','chat'):
 for lang in ('en','ptbr'):
  for i in range(1 if name=='greeting' else 7):
   f=f'{name}-{lang}-{i}.png'
   assert not diff(root.parent/'ui110/after110s'/f,root/'after'/f)
html+='<article><h2>Controle de regressão</h2><p>As sete capturas em inglês do diário e os 16 quadros do Easy Chat nos dois idiomas ficaram idênticos às referências. Abaixo, a tela da saudação de batalha em cada idioma.</p>'+imgs(root/'after/greeting-en-0.png',root/'after/greeting-ptbr-0.png',['English','PT-BR'])+'</article></body></html>'
(root/'galeria111.html').write_text(html,encoding='utf8')

base=root.parent
def pair(title, paths):
    pair='<article><h2>'+title+'</h2><section>'
    for i,p in enumerate(paths):
        im=Image.open(p).convert('RGB')
        assert len(im.getcolors(2**24))>10
        buf=BytesIO()
        im.save(buf,'PNG')
        pair+=f'<figure><figcaption>Jogador {i+1}</figcaption><img alt="{title} · P{i+1}" src="data:image/png;base64,'+b64encode(buf.getvalue()).decode()+'"></figure>'
    return pair+'</section></article>'
body='<h1>G World · Multiplayer</h1><p><a href="#diario" style="color:#6fe2bb">Ver o antes e depois do Diário de Jornada ↓</a></p><p>PC nativo experimental · duas instâncias no Linux, via TCP local. As capturas mostram os dois lados da sessão com equipes preparadas para cada modalidade.</p>'
for n,title in [('jump','Pokémon Jump'),('dodrio','Dodrio Berry Picking'),('crush','Berry Crush · placar')]:
    body+=pair(title,[base/f'lan{n}{i}.bmp' for i in range(2)])
body+='<h2>GBA · Centro de Trocas</h2><p>Cabo virtual do mGBA com início preparado no Centro Pokémon de Viridian.</p>'
for n,title in [(1200,'Entrada'),(2100,'Prévia da troca'),(5200,'Troca'),(7100,'Retorno ao Centro')]:
    body+=pair(title,[base/f'link72/trade-{n}-{i}.png' for i in range(2)])
html=html.replace('<body class="zoom">','<body class="zoom">'+body+'<hr id="diario">').replace('<title>G World · Diário da aventura','<title>G World · Multiplayer e Diário')
(root/'multiplayer.html').write_text(html,encoding='utf8')
print(len(html),html.count('data:image/png'))
