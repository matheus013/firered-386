# Interfaces · etapa 108

A [issue 70](https://github.com/matheus013/pokemon-g-world/issues/70) cobre uma revisão por amostragem. Os 20 grupos da [matriz anterior](UI_UX_107.md) seguem como referência. Os percentuais continuam estimativas. O teste de largura não mede compreensão ou acessibilidade por si só.

## Mudanças e testes

| Grupo | Resultado |
|---|---|
| UX01 e UX05 · início | Na ROM de produção, a seleção alternou EN → PT-BR → EN e manteve o cursor em Hardcore. A confirmação e o Randomizer passaram. No Windows a troca para português foi reproduzida com entrada programada. |
| UX02 · golpes | TIPO, PODER e ACERTO no estojo de TMs. Tipos localizados no resumo e batalha. Medição de 4.814 campos sem estouro. Inspeção das TMs 1, 16 e 50 e posições de golpes. |
| UX03 · Ajuda e Easy Chat | L abre Ajuda nas Opções e B retorna. No perfil, ENCYCLOPEDIA e ENCICLOPÉDIA exercitam 12 caracteres nas duas linhas. Após abrir a lista e voltar, a tela do grupo coincidiu com a inicial. B também abriu a confirmação de cancelamento. |
| UX04 · Nature | Sinais de mais e menos nas estatísticas. Teste de cor nas 25 páginas, conferência visual de Jolly e teste de cancelar, aplicar, voltar e reabrir no editor. |
| UX06 · Opções | Cursor e texto azul escuro. A paleta de origem indica contraste estimado de 4,93 para 1 sobre o cinza. Capturas nos dois idiomas e teste de persistência. |
| UX07 · PC | A barra de título indica F1. No Windows uma mensagem de tecla F1 enviada à janela abriu a ajuda bilíngue. O processo permaneceu ativo ao fechar o diálogo. As teclas Z e X correspondem a A e B. |
| UX08 · salvar | A centralização usa a largura da janela, tenta fonte menor e limita a origem a zero. Revisão por código e simulação de 1.000 larguras. Falta conferir cada nome regional na tela. |

## Cobertura das telas secundárias

O teste de mGBA abriu nove cenários nos dois idiomas em cópias descartáveis. Além de Ajuda e perfil, incluiu nome, cartão, Teachy TV, caixas, Hall da Fama, Fame Checker e a saída da Liga até os créditos. O Hall da Fama usa a rotina normal de gravação em uma cópia isolada. A entrada direta nos créditos foi descartada porque faltava o estado do mapa. O teste rejeita quadros vazios.

As imagens evidenciam texto em inglês incorporado ao cartão, às caixas e aos botões. A [issue 71](https://github.com/matheus013/pokemon-g-world/issues/71) acompanha essas pendências. Correio, trocas, recursos de link, minijogos, reabertura do perfil salvo, controle físico e variações de filtro ficaram sem validação nesta rodada. Para missões, transporte, lojas, Safari e encontros especiais permanecem as evidências históricas. A campanha integral permanece no backlog.

## Reprodução

Na pasta do jogo com uma build preparada, execute os scripts Python em scripts/ com a configuração habitual de cada plataforma.

- test_settings_ui.py, test_ui_layout.py, test_category_ui.py --expanded e test_training_ui.py --language ptbr.
- test_help_chat_ui.py gera as capturas bilíngues no mGBA.
- test_native.py com --platform windows ou linux, --check-gba e --save passou seis casos em cada sistema. test_native_dex.py também passou nos dois idiomas em ambos.
- gallery_ui108.py recebe a pasta local de capturas com before, after, help-chat e windows-{en,ptbr}.png. A galeria separa seis comparações de versões das comparações de idioma e sequência.

SHA-256 da ROM GBA usada nesta etapa, igual ao registrado nas builds de PC.

    8b1770a83f99aeeb52fdd8c826e9c5597928836ea5a27075cde776a281f5bf5f
