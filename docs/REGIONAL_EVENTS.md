# Eventos regionais · etapa 101

O inventário acompanha as 100 áreas que entraram na etapa 98. As 32 de Johto e as 68 de Hoenn têm pelo menos uma interação vinculada a um script. Inclui serviços, diálogos e pistas compartilhadas. Uma área com atendimento ou uma página de diário não equivale a uma missão independente.

## O elo com Pallet

Antes de vencer a Liga de Kanto, a TV da casa do jogador mantém o filme original. Depois da vitória, assista de frente para a tela. O boletim indica a partida em Vermilion e permite começar por New Bark ou Littleroot. Consultar a TV não altera o progresso, os prêmios ou a ordem de viagem.

| Situação | Próximo destino |
|---|---|
| Johto e Hoenn em andamento | Lobby da Battle Tower em Ecruteak e balcões no andar superior dos Centros de Hoenn |
| Título de Johto primeiro | Rota 101 se ainda não iniciou Hoenn ou atendimento nos Centros de Hoenn |
| Registro de Hoenn assinado | DJ no 5º andar da Radio Tower de Goldenrod |
| Transmissão de Hoenn concluída, Johto pendente | Guia em Ecruteak |
| Dois títulos regionais | Assistentes de Elm e Birch. A TV indica qual relatório falta |
| Dois relatórios recebidos | Terminal no Hall da Fama de Ever Grande para escolher a homenagem |
| Homenagem escolhida | Repórter no 6º andar da loja de Goldenrod para as investigações opcionais |
| Transmissão conjunta concluída | Volte a Pallet. A cena na TV muda conforme a dedicação ao farol ou aos marinheiros |

## Orientação e capturas

- Oak explica a experiência para a equipe na entrega do pacote. Na Rota 15, o assistente oferece um Lucky Egg por 50 espécies nacionais, uma única vez. O marcador anterior continua válido.
- Em Ecruteak, o guia acompanha os dois confrontos Rocket antes de retomar as pistas do farol. Em Slateport, após a vitória sobre Magma, use o teleférico na Rota 112 para obter as medições no Mt. Chimney antes de mergulhar na Rota 128.
- A placa no porto de Olivine e o marinheiro da praia explicam o embarque para Lilycove. A visita ao S.S. Aqua é independente.
- No Hardcore ativo, o National Park compartilha a tentativa com a Rota 35. Sair do parque não libera outra captura. O concurso verifica a área e a espécie antes de oferecer a partida. Latios e Jirachi compartilham a cota de Mossdeep. Cancelar a confirmação conserva a tentativa.

## Evidências da etapa 101

Os scripts ficam em `games/super-fire-red/scripts`. Os cenários de mGBA usam cópias descartáveis e estados preparados.

| Teste | Resultado |
|---|---|
| test_story_links.py | 19 cenários por idioma, incluindo o filme inicial, as duas ordens de conclusão e os dois desfechos |
| test_oak_bridge.py | 10 por idioma, incluindo 49 e 50 espécies, recusa, mochila cheia e recarga |
| test_capture_notices.py | 15 por idioma. O teste simula o consumo sem captura pelo início de batalha, verifica a cota e recarrega o save |
| test_dispatch.py | 67 cenários em PT-BR, inclusive os dois confrontos pendentes e as leituras de pressão |
| test_native.py | Seis casos em Windows e seis em Linux, com importação e recarga de uma cópia do save |

Para reproduzir a galeria, rode o script atual `test_story_links.py --capture PASTA --ptbr` em duas cópias compiladas, uma do commit 225f0b83 e outra atual. Passe os dois diretórios `story-pt` a `--render ANTES DEPOIS galeria.html`. A galeria compara 12 diálogos. A validação integral das campanhas no mesmo save continua no backlog de balanceamento.

## Onde começar

- [As duas luzes de Olivine](JOHTO_EVENTS.md) começa no porto após a cura de Ampharos.
- [O sino falso](HOENN_MOUNTAIN_EVENTS.md) começa com Steven em Meteor Falls, após a recepção da Devon.
- [Investigação marítima](HOENN_SEA_EVENTS.md) começa na usina de New Mauville, pela Rota 110.
- Na Rota 134, mergulhe até a Câmara Selada e converse com a cientista. Há três fósseis junto às paredes norte dos fundos das rotas 105, 125 e 129. Examine os três em qualquer ordem. Na sala interna, toque a pedra da direita, a da esquerda e a do meio. Se errar, a sequência recomeça. Se faltar espaço para o PP Max, repita a última pedra.
- No Mt. Silver, fale com a alpinista na neve e leve a notícia à repórter no sexto andar da loja de Goldenrod. Volte à encosta para ouvir o irmão. A mensagem tem prioridade na conversa com a repórter. Fale novamente para retomar o epílogo.

## Transmissão conjunta

A repórter no 6F orienta o jogador até as conclusões de Johto e Hoenn, a entrega dos dois relatórios no Hall de Ever Grande e as quatro investigações. Ao cumprir tudo, ela entrega três Rare Candies uma vez. É possível voltar para ouvir a transmissão ou consultá-la com os cientistas do 2F dos Centros de Hoenn e da Liga. O lobby de Ecruteak orienta a história de Johto. As missões são opcionais para vencer as Ligas.

| Progresso salvo | Campo | Conclusão |
|---|---|---|
| Porto | VAR_0x40CB | 5 |
| Usina | VAR_0x40CC | 6 |
| Fósseis das rotas 105, 125 e 129 | VAR_0x40CD, VAR_0x40CE, VAR_0x40D0 | 1 em cada |
| Acorde da câmara | VAR_0x40D1 | 3 |
| Programa conjunto | VAR_0x40D2 | 1 |
| Recado da neve | VAR_0x40D3 | 2 |
| Montanhas de Hoenn | VAR_0x40E3 | 4 |

## Evidências

O teste test_dispatch.py passou em 61 cenários no mGBA, com estados de entrada preparados. Verifica cada pré-requisito da repórter, a sequência certa e errada das pedras, a interação com cada fóssil, o recado de Mt. Silver, mochila cheia e a recarga do save após o prêmio conjunto. O teste inclui os 20 valores da história de Hoenn entre 0 e 19 distribuídos pelos 16 balcões e seis pontos da história no lobby de Ecruteak. A travessia dos três mergulhos e a da Câmara Selada são testes separados. A galeria compara capturas de duas versões locais. A campanha contínua nos dois modos e o balanceamento permanecem na [issue 25](https://github.com/matheus013/pokemon-g-world/issues/25).

## Interações por mapa

| Mapa | Scripts de interação |
|---|---|
| [Hoenn_AbandonedShip_CaptainsOffice](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_CaptainsOffice/map.json) | `SeaSignal_Wreck` |
| [Hoenn_AbandonedShip_Corridors_1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Corridors_1F/map.json) | `SeaNote_AbandonedShip_Corridors_1F` |
| [Hoenn_AbandonedShip_Corridors_B1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Corridors_B1F/map.json) | `SeaNote_AbandonedShip_Corridors_B1F` |
| [Hoenn_AbandonedShip_Deck](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Deck/map.json) | `SeaNote_AbandonedShip_Deck` |
| [Hoenn_AbandonedShip_HiddenFloorCorridors](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_HiddenFloorCorridors/map.json) | `SeaNote_AbandonedShip_HiddenFloorCorridors` |
| [Hoenn_AbandonedShip_HiddenFloorRooms](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_HiddenFloorRooms/map.json) | `SeaNote_AbandonedShip_HiddenFloorRooms` |
| [Hoenn_AbandonedShip_Room_B1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Room_B1F/map.json) | `SeaNote_AbandonedShip_Room_B1F` |
| [Hoenn_AbandonedShip_Rooms2_1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Rooms2_1F/map.json) | `SeaNote_AbandonedShip_Rooms2_1F` |
| [Hoenn_AbandonedShip_Rooms2_B1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Rooms2_B1F/map.json) | `SeaNote_AbandonedShip_Rooms2_B1F` |
| [Hoenn_AbandonedShip_Rooms_1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Rooms_1F/map.json) | `SeaNote_AbandonedShip_Rooms_1F` |
| [Hoenn_AbandonedShip_Rooms_B1F](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Rooms_B1F/map.json) | `SeaNote_AbandonedShip_Rooms_B1F` |
| [Hoenn_AbandonedShip_Underwater1](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Underwater1/map.json) | `SeaNote_AbandonedShip_Underwater1` |
| [Hoenn_AbandonedShip_Underwater2](../games/super-fire-red/data/maps/Hoenn_AbandonedShip_Underwater2/map.json) | `SeaNote_AbandonedShip_Underwater2` |
| [Hoenn_DewfordTown_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_DewfordTown_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_EverGrandeCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_EverGrandeCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_EverGrandeCity_PokemonLeague_2F](../games/super-fire-red/data/maps/Hoenn_EverGrandeCity_PokemonLeague_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_FallarborTown_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_FallarborTown_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_FortreeCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_FortreeCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_LavaridgeTown_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_LavaridgeTown_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_LilycoveCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_LilycoveCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_MarineCave_End](../games/super-fire-red/data/maps/Hoenn_MarineCave_End/map.json) | `SeaSignal_Marine` |
| [Hoenn_MarineCave_Entrance](../games/super-fire-red/data/maps/Hoenn_MarineCave_Entrance/map.json) | `SeaNote_MarineCave_Entrance` |
| [Hoenn_MauvilleCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_MauvilleCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_MeteorFalls_1F_1R](../games/super-fire-red/data/maps/Hoenn_MeteorFalls_1F_1R/map.json) | `AshBell_MeteorFalls_1F_1R_Talk` |
| [Hoenn_MeteorFalls_1F_2R](../games/super-fire-red/data/maps/Hoenn_MeteorFalls_1F_2R/map.json) | `AshBell_MeteorFalls_1F_2R_Talk` |
| [Hoenn_MeteorFalls_B1F_1R](../games/super-fire-red/data/maps/Hoenn_MeteorFalls_B1F_1R/map.json) | `AshBell_MeteorFalls_B1F_1R_Talk` |
| [Hoenn_MeteorFalls_B1F_2R](../games/super-fire-red/data/maps/Hoenn_MeteorFalls_B1F_2R/map.json) | `AshBell_MeteorFalls_B1F_2R_Talk` |
| [Hoenn_MeteorFalls_StevensCave](../games/super-fire-red/data/maps/Hoenn_MeteorFalls_StevensCave/map.json) | `AshBell_MeteorFalls_StevensCave_Talk` |
| [Hoenn_MirageTower_1F](../games/super-fire-red/data/maps/Hoenn_MirageTower_1F/map.json) | `AshBell_MirageTower_1F_Talk` |
| [Hoenn_MirageTower_2F](../games/super-fire-red/data/maps/Hoenn_MirageTower_2F/map.json) | `AshBell_MirageTower_2F_Talk` |
| [Hoenn_MirageTower_3F](../games/super-fire-red/data/maps/Hoenn_MirageTower_3F/map.json) | `AshBell_MirageTower_3F_Talk` |
| [Hoenn_MirageTower_4F](../games/super-fire-red/data/maps/Hoenn_MirageTower_4F/map.json) | `AshBell_MirageTower_4F_Talk` |
| [Hoenn_MossdeepCity_GameCorner_B1F](../games/super-fire-red/data/maps/Hoenn_MossdeepCity_GameCorner_B1F/map.json) | `CeladonCity_GameCorner_PrizeRoom_EventScript_PrizeClerkMons`, `CeladonCity_GameCorner_PrizeRoom_EventScript_PrizeClerkTMs`, `CeladonCity_GameCorner_PrizeRoom_EventScript_PrizeClerkItems` |
| [Hoenn_MossdeepCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_MossdeepCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_MtPyre_1F](../games/super-fire-red/data/maps/Hoenn_MtPyre_1F/map.json) | `AshBell_MtPyre_1F_Talk` |
| [Hoenn_MtPyre_2F](../games/super-fire-red/data/maps/Hoenn_MtPyre_2F/map.json) | `AshBell_MtPyre_2F_Talk` |
| [Hoenn_MtPyre_3F](../games/super-fire-red/data/maps/Hoenn_MtPyre_3F/map.json) | `AshBell_MtPyre_3F_Talk` |
| [Hoenn_MtPyre_4F](../games/super-fire-red/data/maps/Hoenn_MtPyre_4F/map.json) | `AshBell_MtPyre_4F_Talk` |
| [Hoenn_MtPyre_5F](../games/super-fire-red/data/maps/Hoenn_MtPyre_5F/map.json) | `AshBell_MtPyre_5F_Talk` |
| [Hoenn_MtPyre_6F](../games/super-fire-red/data/maps/Hoenn_MtPyre_6F/map.json) | `AshBell_MtPyre_6F_Talk` |
| [Hoenn_MtPyre_Exterior](../games/super-fire-red/data/maps/Hoenn_MtPyre_Exterior/map.json) | `AshBell_MtPyre_Exterior_Talk` |
| [Hoenn_MtPyre_Summit](../games/super-fire-red/data/maps/Hoenn_MtPyre_Summit/map.json) | `AshBell_MtPyre_Summit_Talk` |
| [Hoenn_NewMauville_Entrance](../games/super-fire-red/data/maps/Hoenn_NewMauville_Entrance/map.json) | `SeaNote_NewMauville_Entrance` |
| [Hoenn_NewMauville_Inside](../games/super-fire-red/data/maps/Hoenn_NewMauville_Inside/map.json) | `SeaSignal_Power` |
| [Hoenn_OldaleTown_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_OldaleTown_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_PacifidlogTown_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_PacifidlogTown_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_PetalburgCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_PetalburgCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_RustboroCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_RustboroCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_SealedChamber_InnerRoom](../games/super-fire-red/data/maps/Hoenn_SealedChamber_InnerRoom/map.json) | `EchoRock`, `EchoIce`, `EchoSteel` |
| [Hoenn_SealedChamber_OuterRoom](../games/super-fire-red/data/maps/Hoenn_SealedChamber_OuterRoom/map.json) | `EchoGuide` |
| [Hoenn_ShoalCave_HighTideEntranceRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_HighTideEntranceRoom/map.json) | `SeaNote_ShoalCave_HighTideEntranceRoom` |
| [Hoenn_ShoalCave_HighTideInnerRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_HighTideInnerRoom/map.json) | `SeaSignal_Shoal` |
| [Hoenn_ShoalCave_LowTideEntranceRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_LowTideEntranceRoom/map.json) | `SeaNote_ShoalCave_LowTideEntranceRoom` |
| [Hoenn_ShoalCave_LowTideIceRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_LowTideIceRoom/map.json) | `SeaSignal_Shoal` |
| [Hoenn_ShoalCave_LowTideInnerRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_LowTideInnerRoom/map.json) | `SeaNote_ShoalCave_LowTideInnerRoom` |
| [Hoenn_ShoalCave_LowTideLowerRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_LowTideLowerRoom/map.json) | `SeaNote_ShoalCave_LowTideLowerRoom` |
| [Hoenn_ShoalCave_LowTideStairsRoom](../games/super-fire-red/data/maps/Hoenn_ShoalCave_LowTideStairsRoom/map.json) | `SeaNote_ShoalCave_LowTideStairsRoom` |
| [Hoenn_SlateportCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_SlateportCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_SootopolisCity_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_SootopolisCity_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Hoenn_TerraCave_End](../games/super-fire-red/data/maps/Hoenn_TerraCave_End/map.json) | `SeaSignal_Terra` |
| [Hoenn_TerraCave_Entrance](../games/super-fire-red/data/maps/Hoenn_TerraCave_Entrance/map.json) | `SeaNote_TerraCave_Entrance` |
| [Hoenn_Underwater_MarineCave](../games/super-fire-red/data/maps/Hoenn_Underwater_MarineCave/map.json) | `SeaNote_Underwater_MarineCave` |
| [Hoenn_Underwater_Route105](../games/super-fire-red/data/maps/Hoenn_Underwater_Route105/map.json) | `Echo105` |
| [Hoenn_Underwater_Route125](../games/super-fire-red/data/maps/Hoenn_Underwater_Route125/map.json) | `Echo125` |
| [Hoenn_Underwater_Route129](../games/super-fire-red/data/maps/Hoenn_Underwater_Route129/map.json) | `Echo129` |
| [Hoenn_Underwater_Route134](../games/super-fire-red/data/maps/Hoenn_Underwater_Route134/map.json) | `EchoMouth` |
| [Hoenn_Underwater_SealedChamber](../games/super-fire-red/data/maps/Hoenn_Underwater_SealedChamber/map.json) | `EchoAir` |
| [Hoenn_VerdanturfTown_PokemonCenter_2F](../games/super-fire-red/data/maps/Hoenn_VerdanturfTown_PokemonCenter_2F/map.json) | `TwoIsland_House_EventScript_MoveManiac`, `LavenderTown_House2_EventScript_NameRater`, `FuchsiaCity_House3_EventScript_MoveDeleter`, `DispatchTravel` |
| [Johto_EcruteakCity_BattleTowerLobby](../games/super-fire-red/data/maps/Johto_EcruteakCity_BattleTowerLobby/map.json) | `EventScript_TrainingCoach`, `Hoenn_RustboroCity_DevonCorp_2F_Effort`, `Hoenn_RustboroCity_DevonCorp_2F_Friendship`, `DispatchJohto` |
| [Johto_GoldenrodCity_DepartmentStore_6F](../games/super-fire-red/data/maps/Johto_GoldenrodCity_DepartmentStore_6F/map.json) | `Johto_GoldenrodCity_DepartmentStore_6F_Clerk`, `DispatchDesk`, `GoldenrodLift_Select` |
| [Johto_MtSilver_MountainSide](../games/super-fire-red/data/maps/Johto_MtSilver_MountainSide/map.json) | `SilverTrail` |
| [Johto_MtSilver_Snow](../games/super-fire-red/data/maps/Johto_MtSilver_Snow/map.json) | `SilverBell` |
| [Johto_NationalPark](../games/super-fire-red/data/maps/Johto_NationalPark/map.json) | `Park_Judge`, `Park_Butterfree`, `Park_Pinsir`, `Park_Scyther` |
| [Johto_OlivineCity_PortInside](../games/super-fire-red/data/maps/Johto_OlivineCity_PortInside/map.json) | `Johto_OlivineCity_PortInside_Talk`, `OlivinePort_Notice` |
| [Johto_SSAqua_1F_Corridor](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Corridor/map.json) | `AquaBoard_1F` |
| [Johto_SSAqua_1F_Room1](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room1/map.json) | `AquaCabin_Guide` |
| [Johto_SSAqua_1F_Room2](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room2/map.json) | `AquaTalk_1F_Room2` |
| [Johto_SSAqua_1F_Room3](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room3/map.json) | `AquaTalk_1F_Room3` |
| [Johto_SSAqua_1F_Room4](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room4/map.json) | `AquaTalk_1F_Room4` |
| [Johto_SSAqua_1F_Room5](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room5/map.json) | `AquaTalk_1F_Room5` |
| [Johto_SSAqua_1F_Room6](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room6/map.json) | `AquaTalk_1F_Room6` |
| [Johto_SSAqua_1F_Room7](../games/super-fire-red/data/maps/Johto_SSAqua_1F_Room7/map.json) | `AquaTalk_1F_Room7` |
| [Johto_SSAqua_2F_Corridor](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Corridor/map.json) | `AquaBoard_2F` |
| [Johto_SSAqua_2F_Room1](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Room1/map.json) | `AquaTalk_2F_Room1` |
| [Johto_SSAqua_2F_Room2](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Room2/map.json) | `AquaTalk_2F_Room2` |
| [Johto_SSAqua_2F_Room3](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Room3/map.json) | `AquaTalk_2F_Room3` |
| [Johto_SSAqua_2F_Room4](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Room4/map.json) | `AquaTalk_2F_Room4` |
| [Johto_SSAqua_2F_Room5](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Room5/map.json) | `AquaPulse_Witness` |
| [Johto_SSAqua_2F_Room6](../games/super-fire-red/data/maps/Johto_SSAqua_2F_Room6/map.json) | `AquaTalk_2F_Room6` |
| [Johto_SSAqua_3F_Corridor](../games/super-fire-red/data/maps/Johto_SSAqua_3F_Corridor/map.json) | `AquaBoard_3F` |
| [Johto_SSAqua_B1F_Corridor](../games/super-fire-red/data/maps/Johto_SSAqua_B1F_Corridor/map.json) | `AquaBoard_B1F` |
| [Johto_SSAqua_B1F_Room1](../games/super-fire-red/data/maps/Johto_SSAqua_B1F_Room1/map.json) | `AquaTalk_B1F_Room1` |
| [Johto_SSAqua_B1F_Room2](../games/super-fire-red/data/maps/Johto_SSAqua_B1F_Room2/map.json) | `AquaTalk_B1F_Room2` |
| [Johto_SSAqua_B1F_Room3](../games/super-fire-red/data/maps/Johto_SSAqua_B1F_Room3/map.json) | `AquaTalk_B1F_Room3` |
| [Johto_SSAqua_B1F_Room4](../games/super-fire-red/data/maps/Johto_SSAqua_B1F_Room4/map.json) | `AquaTalk_B1F_Room4` |
| [Johto_SSAqua_B1F_Room5](../games/super-fire-red/data/maps/Johto_SSAqua_B1F_Room5/map.json) | `AquaTalk_B1F_Room5` |
| [Johto_SSAqua_CaptainsOffice](../games/super-fire-red/data/maps/Johto_SSAqua_CaptainsOffice/map.json) | `Johto_SSAqua_CaptainsOffice_Talk` |
| [Johto_SSAqua_Deck](../games/super-fire-red/data/maps/Johto_SSAqua_Deck/map.json) | `AquaTalk_Deck` |
| [Johto_SSAqua_Exterior](../games/super-fire-red/data/maps/Johto_SSAqua_Exterior/map.json) | `AquaPierWatch` |
| [Johto_SSAqua_Kitchen](../games/super-fire-red/data/maps/Johto_SSAqua_Kitchen/map.json) | `AquaTalk_Kitchen` |
