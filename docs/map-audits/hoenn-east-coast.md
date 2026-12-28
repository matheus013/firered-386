# Costa leste de Hoenn

O mGBA completou **266 movimentos contínuos** entre Lilycove e a Rota 125,
com retorno à célula inicial. O percurso passou por Mossdeep nos dois sentidos.
Todas as posições foram conferidas com Surf ativo.

## Por que Mossdeep é necessária

A Rota 124 e a Rota 125 compartilham uma borda de mapa. As células de água
compatíveis dessa borda ficam fora da área alcançável de Lilycove. A conexão
com a cidade de Mossdeep resolve o acesso mantendo as colisões originais.
O teste de regressão remove Mossdeep apenas em memória e confirma que a Rota
125 deixa de ser alcançável a partir da mesma célula.

## Evidências da execução

| PNG | Comando | Local | Coordenadas |
| ---: | ---: | --- | --- |
| 0 | 0 | Lilycove | 74, 16 |
| 1 | 6 | Rota 124 | 0, 26 |
| 2 | 106 | Mossdeep | 0, 6 |
| 3 | 133 | Rota 125 | 20, 39 |
| 4 | 134 | Mossdeep | 20, 0 |
| 5 | 161 | Rota 124 | 79, 46 |
| 6 | 261 | Lilycove | 79, 16 |
| 7 | 266 | Lilycove | 74, 16 |

O registro final começa com `case=1 stage=3 text=0b012b344a100100`. Os
oito PNGs de 240 × 160 passaram pela verificação de integridade. Os grupos
de gráficos aquáticos 432, 464, 496 e 480 mudaram durante a observação
na Rota 124. Os arquivos locais ficam em
`games/super-fire-red/output/tests/hoenn-east-coast/`.

O teste posiciona o jogador na água em Lilycove uma vez, no início do jogo.
Depois disso, o controle direcional conduz toda a viagem. A preparação concede
a quinta insígnia, Blastoise no nível 100 com Surf e Repel, e marca os
treinadores como derrotados. O teste cobre o acesso à primeira célula da
Rota 125, sem avaliar interiores, história, encontros ou obtenção de Surf.

## Geografia e limites

Os lotes 16 e 17 adicionam as Rotas 124 a 134 e os exteriores de Pacifidlog
e Mossdeep. A comparação com a cópia local de Emerald na revisão
`731ad5bfd6e6f265508d0efcca0ba42f9dcf5881` cobriu 49.600 células e
12.697.600 pixels estáticos, com elevação e colisão preservadas. Os relatórios
por mapa estão nesta pasta com o sufixo `-pixels.json`.

As quatro correntes usam os comportamentos direcionais do FireRed. A análise
estática encontrou um trajeto até Slateport passando por Pacifidlog, com
desembarques em bancos de areia. Essa parte ainda depende de validação
contínua em emulador. As passarelas de Pacifidlog são fixas. As entradas
pendentes estão listadas em [lote 16](hoenn-batch16.json) e
[lote 17](hoenn-batch17.json). Não há acesso subaquático nesta etapa.

## Reprodução

Em Linux, use uma cópia descartável da compilação instrumentada de
`games/super-fire-red/scripts/test_sea_routes.py` da mesma revisão.
O exemplo considera essa compilação em `/tmp/routes-test`.

```bash
unset DEWFORD_ACTIVE
python3 -B scripts/test_hoenn_east_coast.py
build=$(mktemp -d)
cp -a /tmp/routes-test/. "$build/"
python3 -B scripts/run_hoenn_east_coast.py "$build"
```

Confira `$build/east-results/results.json`, `emulator.log` e as imagens
`coast-case1-step0.png` a `coast-case1-step7.png` na mesma pasta.
