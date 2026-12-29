# Travessias de montanha e mergulho em Hoenn

Os 29 mapas das montanhas, das cavernas de maré e das cavernas Terra e Marine usam desenhos novos com peças gráficas locais. O [catálogo](GEOGRAPHY_GITHUB.md) serviu para conferir nomes e destinos. Os trajetos abaixo foram verificados no mGBA em cópias instrumentadas da compilação GBA.

| Partida preparada | Caminho verificado | Resultado |
|---|---|---|
| Rota 114 | Meteor Falls, sala de Steven, dois porões e saída na Rota 115 | 101 comandos |
| Rota 115 | Retorno pela segunda sala e pelo porão até a Rota 114 | 77 comandos |
| Rota 111 | Quatro andares de Mirage Tower e volta à mesma porta | 106 comandos |
| Rota 122 | Mt. Pyre do térreo ao 6F e volta | 164 comandos |
| Rota 122 | Segundo caminho pelo exterior até o cume e volta | 93 comandos |
| Rota 113 | Terra Cave, sala final e volta | 40 comandos |
| Rota 125 | Shoal Cave, ramo da maré alta e volta | 68 comandos |
| Rota 125 | Shoal Cave, escadas na maré baixa e volta | 70 comandos |
| Rota 125 | Shoal Cave, sala inferior e câmara de gelo e volta | 68 comandos |
| Rota 127 em Surf | Mergulho, Marine Cave, emersão interna, sala final e trajeto inverso até a superfície | 30 comandos |
| Rotas 105, 125 e 129 em Surf | Mergulho e emersão nas coordenadas (24,51), (70,20) e (40,11) | 3 casos de 2 comandos |

Cada caso prepara apenas a posição inicial e o estado do jogo. As transições são feitas por comandos no emulador. As provas são pontuais, sem encontros ativos. Os três mergulhos curtos validam as ligações nos pontos indicados. O retorno ao ar livre na Marine Cave foi verificado após corrigir as peças da porta interna.

## Como reproduzir

Os testes alteram a cópia de compilação que recebem. Use uma pasta descartável separada para cada comando e mantenha a variável DEWFORD_ACTIVE desativada. Na pasta games/super-fire-red execute os comandos abaixo com caminhos para as respectivas cópias compiladas.

```sh
python3 -B scripts/test_hoenn_mountains.py /tmp/montanhas
python3 -B scripts/test_shoal_terra_marine.py /tmp/mares
python3 -B scripts/test_shoal_terra_marine.py /tmp/mergulho --marine
python3 -B scripts/test_dive_routes.py /tmp/rotas
```

## Limites

As variantes de maré coexistem como caminhos diferentes. As entradas de Terra Cave e Marine Cave são fixas. As salas cobrem circulação e retorno. Eventos, recompensas, variação com o relógio, obstáculos adicionais e decoração final exigem trabalho separado. A sala de Steven é um destino geográfico. O teste não verifica uma batalha contra ele.

## Percursos complementares

Na Rota 134, test_sealed_chamber.py confirmou o mergulho, as duas salas e o retorno à superfície em 30 comandos. A entrada da sala interna foi corrigida após a primeira execução. Os três pontos adicionais de mergulho cobrem 105, 125 e 129. O teste não inclui um novo enigma dos Regis.
