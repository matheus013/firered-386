# Hoenn · O sino falso

Depois da primeira visita à Devon de Rustboro, Steven identifica uma caixa violada em Meteor Falls. Cinzas vermelhas levam à Mirage Tower e um ímã roubado põe os navios em risco perto do Mt. Pyre. A investigação é opcional e permanece disponível após a Liga.

## Caminho

| Local | Ação | Estado após a ação |
|---|---|---:|
| Meteor Falls, caverna de Steven | Fale com Steven depois de alcançar 5 em `VAR_HOENN_STORY`. | 1 |
| Mirage Tower, 4F | Mostre as cinzas à pesquisadora e descubra como o ímã afeta o sino. | 2 |
| Mt. Pyre, cume | Siga pelo exterior a partir do térreo. Confirme que a guarda deve retirar o ímã. Recusar mantém a opção disponível. | 3 |
| Meteor Falls, caverna de Steven | Informe o resultado e receba um Star Piece. Volte se faltar espaço. | 4 |

O arco usa `VAR_0x40E3` e não escreve em `VAR_HOENN_STORY`. A recompensa só confirma o estado 4 quando a mochila aceita o item. Steven passa a orientar a visita ao estaleiro, ao Mt. Chimney ou à válvula azul da Seafloor Cavern conforme o andamento da história de Hoenn. Os outros 14 personagens das três áreas oferecem pistas sobre as rotas, a carga e o sino.

## Verificação

- `games/super-fire-red/scripts/test_hoenn_mountains.py` passou nos cinco trajetos de ida e volta após o posicionamento dos 17 personagens. Os mapas e as saídas foram preservados.
- `games/super-fire-red/scripts/test_ash_bell.py` confirmou 30 situações em inglês e 31 em português no mGBA. A rodada adicional em português simulou uma pilha cheia de 999 Star Pieces e confirmou que a missão continuou no estado 3 sem descartar o prêmio. Entre elas estão os 17 diálogos, a visita antes da Devon, a chegada fora de ordem, a recusa, a aceitação, o acesso após o final da história, a entrega e a recarga do save. A segunda conversa após a recarga manteve exatamente um Star Piece.
- Para repetir, forneça o caminho de uma cópia descartável de uma build GBA ao script e use `--ptbr` para a variante em português de `test_ash_bell.py`. Os cenários usam posições e marcadores iniciais preparados. O teste de save carrega o resultado do cenário anterior. Não há comprovação de campanha contínua, jogabilidade no PC ou batalha contra Steven.
