# Auditoria das Safari Zones

Base `c37b7c4c` da etapa 105. O SHA-256 da ROM anterior à instrumentação foi `2fea5b56ed5f13e9eb36c353e23d30b22907fbbcc71bd65c7701c9b1d00499a7`.

## Checagens repetidas nesta rodada

- `python scripts/test_safari_catalog.py` passou nos 16 habitats e 367 entradas de encontro. Confere a seção regional, a quantidade de posições, níveis e espécies não vazias nas tabelas de FireRed.
- `python3 scripts/test_safari_exit.py BUILD` passou nas quatro configurações abaixo. Cada execução no mGBA usou uma cópia isolada da compilação GBA.

| Origem | Opção | Resultados |
|---|---|---:|
| Johto | padrão | 6/6 |
| Kanto | `--kanto` | 6/6 |
| Hoenn | `--hoenn` | 6/6 |
| Casa de descanso de Hoenn | `--lodge` | 6/6 |

Os 24 casos cobrem desistência, esgotamento das bolas, contador a um passo, captura com a última bola, contador já zerado e fuga sem bolas restantes. O teste prepara os estados finais e verifica o retorno à portaria correta, a limpeza dos contadores e a retomada do movimento. Ele simula os resultados de batalha.

## Entrada paga e captura em Kanto

O novo `test_kanto_safari_capture.py BUILD` passou no mGBA com e sem `--ptbr`. A partida de teste começa dentro da portaria de Fuchsia, com um Pokémon e 500 em dinheiro. O jogador entra, paga 500 e recebe 30 Safari Balls e 600 passos. A partir daí, o teste caminha até a grama, encontra um Pokémon sem forçar a espécie ou a captura, confere sua inclusão no time, sai pelo menu e dá um passo na portaria. O saldo continua zerado e os contadores são limpos na saída.

| Idioma | Bolas restantes após a captura | Pokémon no time após a saída |
|---|---:|---:|
| PT-BR | 26 | 2 |
| Inglês | 22 | 2 |

## Limites

Há testes de captura em campo nas três regiões. A revisão das tabelas não confirma que todos os encontros possam ser acessados caminhando. Esta rodada não repetiu a matriz no PC nativo nem validou uma partida contínua nas três regiões.
