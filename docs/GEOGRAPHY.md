# Geografia de Johto e Hoenn

## Etapa 98 · Geografia regional

Foram registrados 100 mapas novos, 32 em Johto e 68 em Hoenn. O [catálogo](GEOGRAPHY_GITHUB.md) tem 91 referências atendidas por mapas ou variantes locais. O [teste do catálogo](../scripts/test_geography_catalog.py) confere os destinos e o tamanho dos layouts. A [auditoria de conexões](../scripts/test_region_warp_graph.py) verifica a ida e a volta no grafo. Os dois testes juntos não simulam colisões, bandeiras de história ou toda a campanha.

| Região | Mapas conectados | Saídas com destino válido | Conexões direcionais |
|---|---:|---:|---:|
| Johto | 254 | 669 | 94 |
| Hoenn | 350 | 947 | 156 |
| Total | 604 | 1.616 | 250 |

Os mapas usam recursos do próprio projeto. O porto aproveita o desenho do S.S. Anne em uma instância independente. Os andares dos Centros compartilham uma planta e preservam retornos separados. O parque integra visita e concurso. Os caminhos de maré coexistem em Shoal Cave. O acampamento troca a luz do cume e a captura do Gyarados altera a margem do lago. A passagem para Victory Road usa o 2F de Kanto. A Câmara Selada compartilha as plantas de Marine Cave, com mapas e saídas independentes.

Veja os testes de [Johto](JOHTO_TRAVERSALS.md), [Hoenn](HOENN_TRAVERSALS.md) e [serviços e navio](HOENN_GAPS.md). A etapa cobre geografia. Relógio, decoração, recompensas, encontros e o teste contínuo das três regiões têm escopos próprios.

## Inventário histórico da etapa 97

A auditoria cobre todos os mapas regionais registrados no G World. A ligação entre mapas foi verificada em ambos os sentidos. Ainda há destinos da geografia original sem mapa equivalente confirmado, mesmo com as rotas numeradas presentes.

| Medida | Johto | Hoenn |
|---|---:|---:|
| Mapas registrados com caminho de ida e volta no grafo | 222/222 | 282/282 |
| Rotas principais pelo identificador | 23/23 (26–48) | 34/34 (101–134) |
| Saídas com destino e índice válidos | 594/594 | 822/822 |
| Conexões direcionais, incluindo mergulho | 94 | 140 |
| Mergulhos e retornos entre mapas | 0 | 12 |
| Portas MB_WARP_DOOR registradas com frente livre após a correção | 85/85 | 116/116 |

O grafo considera conexões, saídas, passagens do ferry e quedas nas Ruínas de Alph. Não modela a obtenção de HMs, obstáculos internos ou o estado da campanha. O teste das portas confere colisão e NPCs fixos na posição imediatamente ao sul. Uma passagem de caverna ou teleporte usa outra regra.

## Correções e evidências

- Goldenrod e Mahogany tinham personagens permanentes na única posição para entrar no ginásio. O teste iniciando uma casa ao sul desses personagens falhou nos dois casos no mGBA. Movendo cada personagem uma casa para oeste, as duas aproximações, entradas, saídas e voltas à rua passaram. O teste anterior começava já sobre o ponto ocupado.
- O atalho do cais Aqua no B2F (32,20) leva ao B1F, saída 4 (31,4), cujo próximo destino é a saída 7 do próprio B1F. O teste preserva essa assimetria específica. O teste no mGBA alcançou o contato no B2F em 127 comandos. A volta de 34 comandos usou o atalho no passo 9 e chegou ao 1F no passo 14. Também passaram os dois caminhos Magma, de 300 e 297 comandos. Os sentidos partiram de estados preparados.
- A ida de Slateport para Faraway Island e a volta são scripts dos marinheiros. O teste de Hoenn agora confere os dois NPCs, comandos de viagem e pontos de desembarque. A área interna da ilha voltou a ser contabilizada no teste.
- Das 64 bordas físicas distintas em Hoenn, três são apenas cenográficas, entre 112/113, 115/114 e Verdanturf/116. A verificação estática compara elevação e colisão na divisa. Para o mar, a auditoria inclui seis pares de mergulho e o corredor de Surf das rotas 40/41. As correntes 132–134 e as travessias com batalhas ainda precisam de validação jogável.

Para repetir, execute na raiz `python -B -m unittest scripts.test_region_warp_graph scripts.test_johto_connectivity scripts.test_hoenn_connectivity` (13 testes). Para os percursos, use cada script em uma compilação descartável, passando seu diretório como argumento. Eles instrumentam a cópia e exigem mGBA.

- [Aproximação dos ginásios](../games/super-fire-red/scripts/test_johto_gym_doors.py)
- [Esconderijos](../games/super-fire-red/scripts/test_hideout_walk.py)

## Viagens inter-regionais e transmissão

Testes pontuais em cópias instrumentadas do GBA, com estados iniciais preparados. Cada linha passou no mGBA. Os testes não compõem uma única campanha.

| Teste em `games/super-fire-red/scripts` | Evidência |
|---|---|
| `test_region_ferry.py` | Cinco casos. Duas viagens completas de Vermilion a Littleroot e a New Bark, cada uma com retorno a Vermilion (23,32) e caminhada até (23,31). Dois cancelamentos e bloqueio antes de concluir Kanto. |
| `test_hoenn_ports.py` | Sete casos, 173 comandos. Travessias entre Slateport e Lilycove, cancelamentos, pré-requisito da Liga e hospedagem. |
| `test_olivine_ferry.py` | Seis casos. Partida de Lilycove para Olivine e Slateport, bloqueios, cancelamento e acesso ao porto. |
| `test_mahogany_ferry.py` | Um percurso de Mahogany a Olivine e embarque para Lilycove. |
| `test_league_broadcast.py` | Um percurso de 1.449 comandos, com os 16 líderes regionais e a Liga já derrotados no estado inicial. O jogador registrou o título no Hall da Fama, saiu pela Victory Road, embarcou em Lilycove no comando 966 e chegou à DJ em Goldenrod. O teste confere os estágios 18 e 19, sem antecipar a transmissão. |

## Destinos a conferir antes de declarar conclusão

- Johto ainda não registra o National Park normal e de concurso, os mapas do porto de Olivine e do S.S. Aqua. O portão liga as rotas 35 e 36. Há variantes de maré no lago, andares, acessos e variantes do Mt. Silver sem par exato.
- Hoenn ainda não registra os conjuntos Abandoned Ship, Meteor Falls, Mirage Tower, Mt. Pyre, New Mauville e Shoal Cave. Também faltam equivalentes confirmados para câmaras e áreas subaquáticas, entre outros destinos opcionais. A Trainer Hill está registrada em Johto. Os destinos de competição do Battle Frontier exigem definição separada do conteúdo da campanha.
- A varredura das células de porta com frente livre encontrou 20 sem saída convencional. Quatro são elevadores por script (loja de Goldenrod, andares 2–5). A [revisão dos outros 16 pontos](DOOR_REVIEW.md) identificou 11 elementos de cenário, três soleiras e duas portas da Trainer Hill, agora com descida por script. Não se atribuiu um destino fictício a essas portas.

| Mapa | Coordenadas locais (x,y) |
|---|---|
| Route34, EcruteakCity, Route38 | (23,50), (57,25), (34,41), respectivamente |
| OlivineCity | (2,15), (6,15), (10,15), (27,15), (31,15), (35,15) |
| GoldenrodCity_BillsHouse | (3,3), (10,3) |
| TrainerHill_Entrance e TrainerHill_Roof | (17,8) e (15,5) |
| Recepções das Battle Tents de Fallarbor, Slateport e Verdanturf | (6,1) em cada uma |

## Inventário de diferenças diretas

A comparação parte dos [manifestos de Johto](map-audits/johto-source.json) e [Hoenn](map-audits/hoenn-source.json). Para cada mapa registrado com o mesmo nome da fonte após retirar o prefixo regional, foram levantados os destinos originais sem nome correspondente na mesma região. Os 957 mapas da fonte HNS incluem outras regiões. Os 518 de Emerald incluem protótipos e mapas de conexão. Nenhum desses totais serve de denominador de conclusão.

As linhas abaixo não representam necessariamente pendências. Há nomes adaptados como os Centros Pokémon de Johto, a creche da Rota 117, o farol e as lojas de Cianwood. O levantamento não alcança mapas adicionais ligados somente a outro destino ausente. Para incorporar conteúdo ausente são necessários os layouts, eventos, tilesets e conversões correspondentes. Os manifestos de auditoria só descrevem os arquivos.

### Johto · 36 nomes de destino sem correspondência direta

| Origem da referência | Destinos a comparar |
|---|---|
| AzaleaTown | AzaleaTown_PokemonCenter |
| BlackthornCity | BlackthornCity_PokemonCenter |
| CherrygroveCity | CherrygroveCity_PokemonCenter |
| CianwoodCity | CianwoodGym, CianwoodHouse1, CianwoodHouse2, CianwoodHouse3, CianwoodPokecenter, CianwoodShop |
| EcruteakCity | BattleFrontier_BattleTowerLobby, EcruteakCity_PokemonCenter |
| Gate_MahoganyTown_Route43 | Mahoganytown |
| Gate_NationalPark | NationalPark_BugContest, NationalPark_Normal |
| GoldenrodCity | GoldenrodCity_DepartmentStore_1F, GoldenrodCity_PokemonCenter, GoldenrodCity_UndergroundEntrance |
| GoldenrodCity_DepartmentStore_2F | GoldenrodCity_DepartmentStoreElevator, GoldenrodCity_DepartmentStore_1F |
| GoldenrodCity_DepartmentStore_3F | GoldenrodCity_DepartmentStoreElevator |
| GoldenrodCity_DepartmentStore_4F | GoldenrodCity_DepartmentStoreElevator |
| GoldenrodCity_DepartmentStore_5F | GoldenrodCity_DepartmentStoreElevator, GoldenrodCity_DepartmentStore_6F |
| MahoganyTown_Gym | Mahoganytown |
| MahoganyTown_House1 | Mahoganytown |
| MtSilver_1F_WaterfallRoom | MtSilver_MountainSide |
| MtSilver_2F | MtSilver_Snow |
| MtSilver_3F | MtSilver_Snow, MtSilver_SummitDay |
| MtSilver_Outside | MtSilver_PokemonCenter |
| NewBarkTown | WorldHub |
| OlivineCity | OlivineCity_Lighthouse, OlivineCity_PokemonCenter, OlivineCity_PortOutside |
| ReceptionGate | Route22, VictoryRoadKanto_B2F |
| RocketHideout_B1F | MahoganyTown_Shop |
| Route26North | Route22 |
| Route32 | Route32_PokemonCenter |
| Route40 | TrainerHill_Courtyard |
| Route42 | Mahoganytown |
| Route43 | LakeOfRageLowTide, Mahoganytown |
| Route44 | Mahoganytown |
| SafariZoneGate | SafariZoneGate_PokemonCenter |
| TrainerHill_Entrance | TrainerHill_Courtyard |
| TrainerHill_Roof | TrainerHill_Elevator |
| VioletCity | VioletCity_PokemonCenter |

### Hoenn · 32 nomes de destino sem correspondência direta

| Origem da referência | Destinos a comparar |
|---|---|
| DewfordTown_PokemonCenter_1F | DewfordTown_PokemonCenter_2F |
| EverGrandeCity_PokemonCenter_1F | EverGrandeCity_PokemonCenter_2F |
| EverGrandeCity_PokemonLeague_1F | EverGrandeCity_PokemonLeague_2F |
| FallarborTown_PokemonCenter_1F | FallarborTown_PokemonCenter_2F |
| FortreeCity_PokemonCenter_1F | FortreeCity_PokemonCenter_2F |
| LavaridgeTown_PokemonCenter_1F | LavaridgeTown_PokemonCenter_2F |
| LilycoveCity_DepartmentStore_1F | LilycoveCity_DepartmentStoreElevator |
| LilycoveCity_DepartmentStore_2F | LilycoveCity_DepartmentStoreElevator |
| LilycoveCity_DepartmentStore_3F | LilycoveCity_DepartmentStoreElevator |
| LilycoveCity_DepartmentStore_4F | LilycoveCity_DepartmentStoreElevator |
| LilycoveCity_DepartmentStore_5F | LilycoveCity_DepartmentStoreElevator |
| LilycoveCity_PokemonCenter_1F | LilycoveCity_PokemonCenter_2F |
| MauvilleCity_PokemonCenter_1F | MauvilleCity_PokemonCenter_2F |
| MossdeepCity_GameCorner_1F | MossdeepCity_GameCorner_B1F |
| MossdeepCity_PokemonCenter_1F | MossdeepCity_PokemonCenter_2F |
| OldaleTown_PokemonCenter_1F | OldaleTown_PokemonCenter_2F |
| PacifidlogTown_PokemonCenter_1F | PacifidlogTown_PokemonCenter_2F |
| PetalburgCity_PokemonCenter_1F | PetalburgCity_PokemonCenter_2F |
| Route105 | Underwater_Route105 |
| Route108 | AbandonedShip_Deck |
| Route110 | NewMauville_Entrance |
| Route110_TrickHousePuzzle1 | Route110_TrickHouseEnd |
| Route111 | MirageTower_1F, TrainerHill_Entrance |
| Route113 | TerraCave_Entrance |
| Route114 | MeteorFalls_1F_1R, TerraCave_Entrance |
| Route115 | MeteorFalls_1F_1R, TerraCave_Entrance |
| Route116 | TerraCave_Entrance |
| Route117 | Route117_PokemonDayCare |
| Route118 | TerraCave_Entrance |
| Route122 | MtPyre_1F |
| Route125 | ShoalCave_LowTideEntranceRoom, Underwater_Route125 |
| Route129 | Underwater_Route129 |
| RustboroCity_PokemonCenter_1F | RustboroCity_PokemonCenter_2F |
| SlateportCity_PokemonCenter_1F | SlateportCity_PokemonCenter_2F |
| SootopolisCity_PokemonCenter_1F | SootopolisCity_PokemonCenter_2F |
| Underwater_Route127 | Underwater_MarineCave |
| VerdanturfTown_PokemonCenter_1F | VerdanturfTown_PokemonCenter_2F |
