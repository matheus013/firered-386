# Hoenn · destinos e equivalências

## Etapa 98 · acessos confirmados no mGBA

### [#32 · Centros Pokémon, Liga, Mossdeep e New Mauville](https://github.com/matheus013/pokemon-g-world/issues/32)

O [teste dos andares e serviços](../games/super-fire-red/scripts/test_hoenn_service_floors.py) passou em 18/18 percursos de ida e volta.

- As 15 escadas rolantes dos Centros e a de Ever Grande levam a salas individuais com o mesmo layout. Cada saída aponta para a escada do próprio térreo, inclusive em Lavaridge, onde já existe a saída para as fontes. Os atendentes oferecem avaliação de apelidos, reaprendizado e exclusão de golpes.
- O Game Corner de Mossdeep ganhou uma sala de prêmios no subsolo. A passagem fica atrás do balcão. A funcionária do quiz continua no térreo.
- A entrada da Rota 110 em (35,24) leva a duas salas da usina de New Mauville. São layouts próprios feitos com o conjunto gráfico da usina local.

O teste verifica as travessias. Ainda falta validar serviços, recompensas e eventos em uma campanha. As seis salas secundárias das tendas mencionadas no inventário ficam fora destes percursos.

### [#31 · Navio abandonado](https://github.com/matheus013/pokemon-g-world/issues/31)

O [teste do navio](../games/super-fire-red/scripts/test_hoenn_wreck.py) passou em 11/11 cenários. A Rota 108 dá acesso ao convés em (29,6). O conjunto de 13 mapas combina recursos locais do S.S. Anne com salas inundadas, duas passagens submersas e um corredor oculto. Os testes incluem as portas nos dois sentidos e uma sequência de Surf, mergulho, travessia submersa, emersão e volta. Não cobrem uma missão de coleta de itens.

Os dois testes usam uma ROM instrumentada em cópia descartável. Cada caso começa perto do ponto que será verificado. Os resultados são locais, sem uma partida contínua ou validação visual do PC. A escada de Ever Grande e o embarque da Rota 108 usam metatiles exclusivos das respectivas posições na versão auditada.

## Inventário histórico da etapa 97

O [inventário geográfico](GEOGRAPHY.md) lista 32 destinos de Emerald sem nome idêntico em Hoenn. Há **um mapa com outro nome, um elevador por script, um final de puzzle integrado, uma atração em outra região e 28 destinos sem equivalente confirmado**. Essa conta mede apenas a primeira ligação ausente. Um único destino pode abrir vários andares.

## Equivalências verificadas · [#32](https://github.com/matheus013/pokemon-g-world/issues/32)

| Destino de referência | Evidência no G World | Decisão |
|---|---|---|
| Route117_PokemonDayCare | A [Rota 117](../games/super-fire-red/data/maps/Hoenn_Route117/map.json) e a sala Hoenn_Route117_DayCare têm saídas recíprocas. O [atendente](../games/super-fire-red/data/maps/Hoenn_Route117_DayCare/scripts.inc) compartilha o serviço da Rota 5. | Aceitar como alias no inventário. Não criar outra porta. |
| LilycoveCity_DepartmentStoreElevator | Os cinco map.json do 1F ao 5F chamam [LilycoveLift_Select](../games/super-fire-red/data/maps/Hoenn_LilycoveCity_DepartmentStore_1F/scripts.inc), com cinco destinos em (2,2). | Manter o menu. Não há cabine separada. |
| Route110_TrickHouseEnd | [TrickReward](../games/super-fire-red/data/maps/Hoenn_Route110_TrickHousePuzzle1/scripts.inc) entrega PP Max no Puzzle1 e orienta a volta à entrada. | Final integrado ao primeiro labirinto. Não comprova os demais puzzles. |
| TrainerHill_Entrance | A [entrada](../games/super-fire-red/data/maps/Johto_TrainerHill_Entrance/map.json) volta ao pátio da Rota 40 de Johto e sobe ao 1F. | Não ligar à Rota 111. A volta levaria o jogador a outra região. |

## Os 28 destinos sem par na etapa 97

| Grupo | Destinos diretos | Escopo e ligações da referência |
|---|---:|---|
| [#30](https://github.com/matheus013/pokemon-g-world/issues/30) Meteor Falls | 1 | Rotas 114 e 115 compartilham o 1F_1R. São cinco mapas, com dois porões e a sala de Steven. Preservar os dois retornos distintos. |
| #30 Mt. Pyre | 1 | Rota 122 ao 1F. Oito mapas, com subida até 6F e ramificação do 1F pelo exterior até o cume. |
| #30 Mirage Tower | 1 | Rota 111 ao 1F. Quatro andares em sequência. Desert Ruins é outro destino. |
| [#31](https://github.com/matheus013/pokemon-g-world/issues/31) Abandoned Ship e Shoal Cave | 2 | Rota 108 ao convés e Rota 125 à entrada de maré baixa. São 13 mapas do navio e sete da caverna. Faltam verificar as saídas nas duas marés e os trajetos submersos do navio. |
| #31 Mergulho | 4 | Underwater_Route105, 125 e 129 e Underwater_MarineCave. Os fundos de 124, 126, 127 e 128 já existentes não substituem essas áreas. Marine Cave inclui ainda entrada e fundo. Sealed Chamber tem submersão e duas salas adicionais fora da contagem direta. |
| #31 Terra Cave | 1 | Uma entrada de referência aparece nas rotas 113, 114, 115, 116 e 118. Não criar cinco atalhos permanentes. Groudon e Kyogre já têm eventos próprios em Cave of Origin B1F e Seafloor Cavern Room9. |
| #32 New Mauville | 1 | Rota 110 à entrada e ao interior da usina. |
| #32 Serviços | 17 | Quinze segundos andares de Centros, 2F da Liga de Ever Grande e B1F do Game Corner de Mossdeep. As salas térreas não comprovam acesso aos andares ausentes. |

As tendas de Fallarbor, Slateport e Verdanturf têm três recepções com quiz. O manifesto também lista três corredores e três salas de combate. Essas seis salas ficam fora dos 32 destinos diretos. Nenhuma equivalência com Battle Frontier foi confirmada.

## Como conferir

No [manifesto local de Emerald](map-audits/hoenn-source.json), resolver cada destino de `links` pelo `id` e obter os nomes de pasta de `path`. Para cada origem com pasta equivalente em `games/super-fire-red/data/maps` após remover `Hoenn_`, agrupar os destinos distintos sem pasta equivalente. Conferir também os eventos e scripts antes de sugerir uma ligação.

A busca pelos nomes de áreas em `.build` e nos caminhos de `git rev-list --objects --all` não encontrou mapas recuperáveis dos complexos ausentes. Os lotes locais 10, 13 e 15 guardam referências a Meteor Falls, Mt. Pyre e Abandoned Ship como destinos. Placas, diálogos e nomes de seções também sobrevivem no projeto. Nenhum deles fornece o conjunto de layout, colisões e saídas necessário para abrir uma passagem. A inspeção foi estática, sem teste de travessia no emulador.
