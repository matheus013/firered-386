"""G World offline UI audit. Run with the path to the ui108 capture directory."""
from pathlib import Path
import sys
from gallery_campaign107 import pair


def main(root):
    page = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Interfaces 108</title><style>
body{max-width:1080px;margin:auto;background:#101727;color:#eff6ff;font:16px/1.5 system-ui;padding:3vw}
small,a,figcaption{color:#75ebc7}p{color:#c1d0e8}h1{font-size:clamp(30px,5vw,54px);margin:8px 0}
article{border-top:1px solid #354055;padding:8px 0 32px}section{display:grid;grid-template-columns:1fr 1fr;gap:2vw}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin-top:8px}
@media(max-width:680px){section{grid-template-columns:1fr;gap:18px}}
</style><small>POKÉMON G WORLD · ETAPA 108</small><h1>Interfaces em jogo</h1>
<p>GBA · 240 × 160 · Comparações entre as etapas 107 e 108. Há cenários preparados em cópias de teste.</p>
<p><a href="#idiomas">Ir aos testes em dois idiomas ↓</a></p>"""
    for title, path, note in [
        ("Novo jogo","settings-ui/intro-mode-en","Esquerda e direita alternam o idioma sem sair da seleção."),
        ("Opções","settings-ui/menu-options-ptbr","O cursor indica o foco. O azul escuro substitui o vermelho."),
        ("Editor de Nature","training-ui-ptbr/coach-nature-02","Os sinais + e − identificam os atributos alterados mesmo sem cor."),
        ("Estojo de TMs","ui-layout/screen-tm-ptbr-1","Rótulos de tipo, poder e acerto em português."),
        ("Batalha","ui-layout/screen-battle-ptbr-0","Categoria e tipo aparecem juntos, agora com FADA."),
        ("Resumo","categories-ui-expanded/ptbr-category-0","Tipos em português ao lado dos golpes.")]:
        page += pair(title,root/"before"/(path+".png"),root/"after"/(path+".png"),note)
    page += '<h1 id="idiomas">Testes bilíngues</h1><p>As duas colunas a seguir mostram a versão atual.</p>'
    page += pair("Windows nativo",root/"windows-en.png",root/"windows-ptbr.png",
                 "Seleção de modo com entrada programada em 1280 × 720.",("English","PT-BR"))
    for title, screen, frame in [
        ("Ajuda","help",1),("Tópicos de ajuda","help",2),("Volta com B","help",4),
        ("Perfil","chat",1),("Palavras","chat",2),("Cancelar edição","chat",6),
        ("Nome","name",0),("Cartão","card",0),("Teachy TV","tv",0),
        ("Fame Checker","fame",0),("Hall da Fama","hall",0)]:
        page += pair(title,*(root/"help-chat"/f"{screen}-{language}-{frame}.png"
                             for language in ("en","ptbr")),
                     "GBA · Alguns textos incorporados à arte continuam em inglês.",("English","PT-BR"))
    page += pair("Saída da Liga e créditos",root/"help-chat/credits-ptbr-exit.png",
                 root/"help-chat/credits-ptbr-0.png","Sequência após o Hall da Fama.",("Saída","Créditos"))
    page += pair("Armazenamento",root/"help-chat/storage-ptbr-0.png",root/"help-chat/card-ptbr-0.png",
                 "Arte com texto em inglês registrada na issue 71.",("Caixas","Cartão"))
    (root/"galeria108.html").write_text(page+"</html>",encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
