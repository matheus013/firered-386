"""Build the offline issue 72 comparisons from local QA screenshots."""
import sys
from pathlib import Path
from PIL import ImageChops
from gallery_campaign107 import pair, visual


def main(root):
    pc = Path(__file__).resolve().parents[1]/"output/native-encounters"
    page = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G World · Velocidade e interface</title>
<style>
body{max-width:1120px;margin:auto;background:#0d1626;color:#eff6ff;font:17px/1.5 system-ui;padding:3vw}
small,a,figcaption{color:#71e7bf}a{margin-right:1em}h1{font-size:clamp(30px,5vw,50px);line-height:1.15}
h2{margin-bottom:0}p{color:#bdcee3;margin:6px 0 20px}article{border-top:1px solid #354055;padding:8px 0 30px}
section{display:grid;grid-template-columns:1fr 1fr;gap:2vw}figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin-top:8px}
@media(max-width:680px){section{grid-template-columns:1fr;gap:18px}}
</style><small>POKÉMON G WORLD · ETAPA 110</small><h1>Velocidade e interface</h1>
<p><a href="#pc">PC nativo</a><a href="#antes">Antes e depois</a><a href="#rotas">Missões</a></p>
<div id="pc"></div>"""
    page += pair("Opções · Velocidade",pc/"windows/speed-en.png",pc/"windows/speed-ptbr.png",
                 "Selecione de 1× a 10× com ← e →. Durante o jogo, 1 a 9 selecionam a velocidade e 0 ativa 10×. Segure Espaço ou RT para acelerar temporariamente.",
                 ("English","PT-BR"))
    page += '<h1 id="antes">Antes e depois</h1>'
    page += pair("Guia dos controles · Windows",root/"pad-008.png",root/"controls.png",
                 "A instrução de Select agora cabe na tela. A primeira captura ocorreu durante a transição com controle físico.")
    page += pair("Opções · última linha das letras",root/"options-draft.png",pc/"windows/speed-ptbr.png",
                 "A primeira versão com nove linhas apagava a base de algumas letras. O ajuste preserva as linhas vizinhas.",("Durante a revisão","Ajustado"))
    for name,title,caption in [
        ("greeting","Easy Chat · GBA","As duas linhas da orientação de batalha aparecem por inteiro."),
        ("fame","Guia de Fama · GBA","O título foi traduzido mantendo os retratos e a paleta.")]:
        old,new = root/"before110",root/"after110s"
        en = name+"-en-0.png"
        if ImageChops.difference(visual(old/en),visual(new/en)).getbbox():
            raise ValueError("English changed "+en)
        pt = name+"-ptbr-0.png"
        page += pair(title,old/pt,new/pt,caption)
    page += '<h1 id="rotas">Missões em dois idiomas</h1><p>Cópias de teste com início preparado e deslocamento por comandos no mGBA. Nome de sete caracteres.</p>'
    for route,step,title in [
        ("rescue",80,"O relato do marinheiro"),("rescue",81,"A travessia"),
        ("signal",80,"A pista da Equipe Rocket"),("signal",85,"O sinal em Hoenn"),("signal",86,"A recompensa")]:
        page += pair(title,*(root/f"{route}{lang}110final"/f"sea-case1-step{step}.png"
                             for lang in ("en","ptbr")),
                     "Resgate · 412 passos" if route=="rescue" else "Transmissor · 2.194 passos",("English","PT-BR"))
    page += '<h1>Troca por cabo</h1><p>Dois jogos no mGBA em sessão preparada. Os Pokémon mudaram de equipe.</p>'
    cable = root.parent/"link72"
    for i in (0,1):
        page += pair(f"Participante {i+1}",cable/f"trade-440-{i}.png",
                     cable/f"trade-3800-{i}.png","Confira a primeira posição da equipe à esquerda.")
    (root/"galeria110.html").write_text(page+"</html>",encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
