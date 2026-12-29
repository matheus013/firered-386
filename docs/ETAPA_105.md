# Interface, tradução e encontros regionais

A ficha em português mostra rótulos, histórico e dados do encontro. As pistas indicam os destinos de Olivine, Nova Mauville e Devon. O pescador acompanha a missão do farol e o Sr. Pokémon lembra a entrega do ovo.

Depois da Liga, receba o prêmio na Rota 121 para alternar a busca entre Hoenn (121), Johto (29) e Kanto (1). Cancelar ou tentar receber com a mochila cheia preserva o destino. As raids lendárias usam oito grupos e mantêm o nível 85. O convite informa a espécie e o nível. Corrigida a contagem de insígnias obtidas fora de ordem.

## Testes pontuais

| Área | Evidência |
|---|---|
| Interface | 4.814 campos medidos sem falhas. Ficha comum, Alpha, shiny e combinações em EN e PT-BR. Opções, editor, 25 naturezas e limite de cura verificados. |
| Tradução | 10.658 entradas sem fallback no catálogo. 25 casos por idioma em cópia instrumentada com estados de missão preparados, incluindo os seis avaliadores com 509 e 510 EVs. |
| Safari | 367 posições de encontros em 16 habitats. 18 saídas testadas nas três regiões, incluindo o fim das bolas. Três cenários de avisos em português. O contador de passos não volta ao máximo ao decrementar zero. |
| Contratos | 16 casos por idioma incluindo recarga, cancelamento e mochila cheia. Seis vitórias no Hardcore e seis capturas com Master Ball em testes separados. Espécie inicial injetada no mGBA. |
| Encontros | 14 limites e 512 sorteios por modo com e sem randomizer. Todos os 17 lendários nos grupos previstos. Seis cenários de batalha incluindo sucessão de horda e HP de raid. 12 verificações de atributos. Depósito, duas recargas e evolução preservaram a identidade do Alpha. |
| Plataformas | GBA SHA-256 `2fea5b56ed5f13e9eb36c353e23d30b22907fbbcc71bd65c7701c9b1d00499a7`. Windows e Linux com 309 unidades C e 361 de dados. Seis verificações por sistema, incluindo importação e regravação. |

As medições cobrem os campos enumerados nos testes. Ainda faltam leitura contextual de textos fora do catálogo, revisão de telas em situações de batalha e percurso contínuo em cada plataforma. Os testes nativos não repetem toda a matriz do mGBA. O painel mantém as estimativas anteriores até uma auditoria integral. A campanha completa segue no backlog junto ao balanceamento.

## Galeria local

Na raiz, execute `python games/super-fire-red/scripts/gallery_campaign105.py output/compare105 output/galeria105.html` com as capturas locais do mGBA. As duas últimas comparações mostram destinos sucessivos na nova versão. As capturas e os binários ficam fora do Git.
