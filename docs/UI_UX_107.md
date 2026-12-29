# Revisão de interface e experiência do jogador · etapa 107

**Resultado** — Nenhum bloqueio P0 ou P1 reproduzido nas telas examinadas. A revisão encontrou instruções conflitantes no Hardcore e rótulos em inglês no modo PT-BR. A aprovação visual integral permanece pendente. A auditoria de largura de textos não cobre todos os estados de foco, transições ou combinações de valores em execução.

## Evidências e limites

A amostra inicial do GBA corresponde ao SHA-256 `bf2318b9f004aa32708c0fac56761426a14607ec5550b5d39d78f78ec2393828`. Foram inspecionados 19 quadros de opções, introdução, batalha, TMs e resumo no mGBA, além das comparações de Pokédex e bolsa. A versão Windows foi observada na Pokédex. A revisão usou capturas existentes e leitura do código. Nenhuma campanha completa foi executada nesta revisão.

- **V** indica inspeção visual da etapa 107. **H** indica captura anterior, útil para direcionar novos testes.
- **C** indica leitura de código ou dados. **N** indica fluxo inventariado sem validação nesta revisão.
- As referências a `src/` e `native/` partem de `games/super-fire-red/`. As capturas locais em `output/` podem ficar fora do Git. Os nomes de pastas de testes abaixo partem de `games/super-fire-red/output/tests/` na VM.

## Achados em ordem de prioridade

| ID | Prioridade e evidência | Problema e impacto | Correção e critério de aceite |
|---|---|---|---|
| UX01 | P2 · V/C | Em `settings-ui/intro-hardcore-review-en.png`, o topo indica A REVIEW e o rodapé A confirm. O jogador pode confirmar pensando que abrirá outra revisão. Ver `src/oak_speech.c`, transição para Task_ConfirmGameMode. | Mostrar a mesma ação nas duas barras. Ao voltar com B, restaurar a indicação de revisão. Repetir nos dois modos e idiomas, inclusive após cancelar. |
| UX02 | P2 · V | Em `ui-layout/screen-tm-ptbr-{1,16,50}.png`, TYPE, POWER e ACCUR permanecem em inglês. Em `screen-battle-ptbr-{0..3}.png`, aparecem STA/GRASS, ESP/FAIRY e STA/PSYCHC. A legenda exige conhecer abreviações em dois idiomas. | Revisar os elementos gráficos de tipo e atributos, definir convenção para status e PS/HP entre batalha, resumo e TM. Manter os nomes próprios conforme a política do projeto. Conferir todas as categorias em 240×160. |
| UX03 | P2 · C | Na leitura inicial, HelpSystemRenderText em `src/help_system_util.c` desenhava o texto de origem mesmo com medição localizada. A montagem de frases em `src/easy_chat.c` também usava palavras originais. | Arquivos alterados durante a revisão. Revalidar visualmente a ajuda, quebras, paginação e rótulos de até 12 caracteres. No Easy Chat, conferir palavra na lista, frase montada e reabertura após salvar. |
| UX04 | P2 · H | Em `docs/images/training-nature-ptbr.png`, os efeitos sobre os atributos dependem da distinção entre vermelho e verde. Pode haver dúvida sobre qual atributo aumenta. | Acrescentar sinais + e − ou setas junto aos atributos. Verificar em escala de cinza, inclusive Nature neutra e troca cancelada. |
| UX05 | P2 · C/V | `src/game_settings.c` inicia em inglês. A amostra de introdução mostra apenas EN. Quem inicia diretamente pode chegar à decisão de dificuldade sem descobrir PT-BR nas opções. | Tornar a escolha de idioma visível antes de iniciar ou indicar o caminho na tela inicial. Verificar o primeiro uso sem save e a persistência após reiniciar. |
| UX06 | P3 · V | Nas duas capturas `settings-ui/menu-options-*.png`, o texto vermelho em fundo claro merece conferência em telas pequenas. Um quadro isolado não determina se o cursor desaparece durante a navegação. | Validar foco durante um ciclo de animação inteiro, sem depender só de cor. Comparar na escala nativa e com suavização. |
| UX07 | P3 · C/V | O PC exibe botões de GBA. No mapeamento padrão de `native/runtime/src/platform/sdl2.c`, A corresponde a Z e B a X. As teclas A e S correspondem a L e R. | Disponibilizar legenda de teclado consultável, incluindo Enter para Start, pausa e filtro. Conferir teclado e controle separadamente. |
| UX08 | P3 · C | `src/start_menu.c` centraliza o nome do mapa na janela de salvar com 112 px e conversão sem limite inferior. A maior largura medida nos nomes de origem de `src/data/region_map/region_map_sections.json` foi 96 px. Risco futuro para nomes localizados mais longos. | Limitar a coordenada e testar o texto final de GetMapNameGeneric em ambos os idiomas. Não houve corte demonstrado nessa janela. |

## Inventário por fluxo

| Interface | Evidência | Alcance e verificação que falta |
|---|---|---|
| Inicialização, título, novo jogo, continuar e apagar | N | Examinar primeiro uso, save incompatível, confirmação destrutiva e recuperação de erro. |
| Dificuldade, Randomizer, instruções | V/C | Seleção, revisão Hardcore, Randomizer ligado e desligado e controles em EN. Falta a sequência equivalente em PT-BR. |
| Nome, gênero, rival e escolha de inicial | N | Usar nome máximo, acentos, exclusão, retorno e nomes aleatórios longos. |
| Opções | V | Rótulos EN e PT-BR cabem nos quadros observados. Verificar foco, ordem de leitura e persistência. |
| Campo, menu Start, mapa, salvar | C/H | Conferência parcial da largura no salvamento. Falta navegar com todos os itens liberados, mapas das três regiões e destinos de Fly. |
| Diálogos, escolhas, missões, acompanhantes, puzzles, trem e navios | N | Conferir caixa com nomes máximos, destino, custo, indicação de bloqueio e retomada após B. |
| Pokédex | V | `output/compare107/post{0,3,4}.png` na raiz. Entradas observadas de Meowth e Pikachu legíveis. Faltam busca, ordenação, área, tamanho e espécies desconhecidas. |
| Cartão, Fame Checker e Quest Log | N | Conferir contadores máximos, nomes e retorno ao campo. |
| Equipe, resumo, aprender e esquecer golpe | V parcial | `categories-ui-expanded/ptbr-category-{0..4}.png` mostra detalhes separados. Faltam seis membros, ovos, troca, cancelamento e golpes longos. |
| Batalha individual e dupla | V parcial | Quatro posições de golpes sem colisão visível na amostra individual. Faltam alvos em dupla, troca forçada, efeitos, derrota e restrições Hardcore. |
| Bolsa, TMs, HMs, berries, itens-chave | V parcial | `output/guard107/pre.png` e `post.png` mostram cinco bolas, VOLTAR e aviso legível. As três TMs verificadas cabem. Faltam bolso vazio, descarte, registro e uso no campo. |
| Centros, editor EV/IV/Nature | H | `docs/images/ui-review-ivs-ptbr.png` e `ui-review-normal-editor-ptbr.png` sem colisão aparente. Revalidar bloqueios pré-Liga, teto de EV, confirmação e limite de curas. |
| Lojas e cassino | H parcial | `shops/0-hardcore-passed.png` mostra retorno ao campo. Faltam capturas de compra, venda, preço máximo, saldo insuficiente, moedas e prêmios. |
| PC de armazenamento, correio, creche e trocas | N | Verificar caixas cheias, retirada do último membro, mensagens e confirmação antes de liberar. |
| Safari Zones | H | `output/safari106/sea-case1-step20.png` e `sea-case1-step51.png` na raiz mostram ingresso e apelido. Verificar passos, bolas, saída e nomes nas três regiões. |
| Raids, contratos, hordas e Alphas | H parcial | `output/compare105/raidpost.png` mostra espécie, região, nível e decisão legíveis. `desk1.png` mostra contrato com texto vermelho. Faltam distintivo Alpha, alvos, recompensas e estados esgotados. |
| Ginásios, Liga, Hall da Fama, créditos e pós-jogo | N | Conferir insígnias, transição entre regiões, revanche, salvamento e retorno ao mapa. |
| Ajuda, Teachy TV e Easy Chat | C parcial | Repetir UX03 em execução. Teachy TV sem inspeção visual. |
| Link, Union Room, Mystery Gift e minijogos | N | Confirmar primeiro o que permanece acessível em cada plataforma. Testar espera, desconexão, cancelamento, Dodrio, Berry Crush e Pokémon Jump quando disponíveis. |
| PC Windows e Linux | V parcial/C | `output/compare107/windowspost.png` mostra 960×640 centralizados em 1280×720, sem distorção aparente. Falta reproduzir no Linux, em tela cheia, com troca de filtro, teclado, controle e redimensionamento. |

## Critério para encerrar a revisão

1. Repetir UX01 a UX05 na build final, registrando hash, idioma, plataforma, entrada usada e quadros antes e depois.
2. Para cada fluxo acessível marcado N ou H, capturar abertura, foco, estado extremo ou erro e saída com B. Marcar funcionalidades removidas como fora de escopo após confirmar sua indisponibilidade.
3. Comparar GBA em 240×160 e PC com e sem filtro. Recusar texto cortado, foco invisível, comandos contraditórios, informação transmitida apenas por cor e ações irreversíveis ambíguas.
4. Registrar as exceções intencionais de nomenclatura. Contar separadamente tradução, medição de largura e inspeção visual de fluxos.

## Reteste da etapa 107

UX01 foi corrigido e confirmado na captura em inglês do Hardcore. O cabeçalho e o rodapé indicam confirmação. UX03 recebeu busca de texto localizado na Ajuda e limite de comprimento no Easy Chat. Falta percorrer esses dois fluxos na build final. As demais verificações seguem na [issue 70](https://github.com/matheus013/pokemon-g-world/issues/70).
