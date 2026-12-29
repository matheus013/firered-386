# Johto · equivalências geográficas da etapa 97

Esta revisão classifica os destinos de Johto do [inventário de geografia](GEOGRAPHY.md) a partir dos arquivos `map.json`, dos eventos e do [manifesto local HNS](map-audits/johto-source.json). Uma função equivalente não garante o mesmo desenho ou os mesmos eventos.

## Parque, porto e montanha

| Issue | Funcionamento no G World | Conteúdo sem equivalente confirmado |
|---|---|---|
| [#27](https://github.com/matheus013/pokemon-g-world/issues/27) | O portão atende as rotas 35 e 36. Os personagens falam do concurso. Só existem duas saídas, ambas para as rotas. | `NationalPark_Normal`, `NationalPark_BugContest`, entrada, regras do concurso e retorno ao portão. |
| [#28](https://github.com/matheus013/pokemon-g-world/issues/28) | O embarque em Olivine usa o evento de viagem para Lilycove. O farol tem três andares. | `OlivineCity_PortOutside`, `OlivineCity_PortInside` e 11 mapas do S.S. Aqua. São 1F, B1F, cabine do capitão, cabine do jogador e cabines NE, NNE, NW, SE, SSE, SSW e SW. A viagem existente precisa continuar disponível. |
| [#29](https://github.com/matheus013/pokemon-g-world/issues/29) | Da Rota 28, o exterior do Mt. Silver dá acesso ao Centro e ao 1F. As salas de itens e de Moltres usam os identificadores ALCOVE e BASIN. O 1F leva ao 2F, ao 3F e ao cume por ligações sucessivas. | As ligações diretas dispensam `MountainSide` e `Snow`. O cume único atende a subida, sem os dois layouts `SummitDay` e `SummitNight`. |
| [#29](https://github.com/matheus013/pokemon-g-world/issues/29) | A Rota 43 chega ao Lake of Rage, com duas casas e o encontro do Gyarados vermelho. | O manifesto descreve também `LakeOfRageLowTide`. O jogo liga a rota ao lago comum nos dois sentidos. |

## Outros nomes do inventário

| Destino da fonte | Correspondência observada |
|---|---|
| Centros Pokémon | Azalea, Blackthorn, Cherrygrove, Cianwood, Ecruteak, Goldenrod, Olivine, Rota 32, Safari Zone Gate e Violet usam `PokemonCenter_1F`. Mt. Silver usa `MtSilver_Outside_PokemonCenter_1F`. |
| CianwoodGym, House1–3 e Shop | `CianwoodCity_Gym`, `CianwoodCity_House1` a `House3` e `CianwoodCity_Mart`. |
| Mahoganytown e MahoganyTown_Shop | A cidade usa `MahoganyTown`. A loja `MahoganyTown_Mart` contém a passagem para o B1F dos Rocket. |
| Goldenrod | A loja `GoldenrodCity_Mart` ocupa o 1F. O evento `GoldenrodLift_Select` atende 1F–5F. Falta o 6F. As entradas subterrâneas são North e South. |
| TrainerHill | O portão da Rota 40 conduz direto à entrada. Quatro andares ligam a entrada ao telhado. Sem pátio separado ou elevador confirmado. |
| ReceptionGate e Route26North | O portão liga o norte da Rota 26 à Rota 28. Faltam as conexões da referência com a Rota 22 e VictoryRoadKanto_B2F. |
| WorldHub e BattleFrontier_BattleTowerLobby | A viagem regional usa o ferry. Um mapa de hub em uma cópia piloto não comprova destino ativo na campanha. Não há lobby correspondente confirmado em Ecruteak. |

## Evidências no mGBA

Execute cada script em `games/super-fire-red/scripts` com uma cópia compilada descartável como primeiro argumento. Os percursos têm estados iniciais preparados e independentes.

| Script | Resultado |
|---|---|
| `test_johto_lake_park.py` | Três idas e voltas. Rota 43 (12,0) ↔ lago (28,46), Rota 35 (17,6) ↔ portão (7,13) e Rota 36 (17,20) ↔ portão (48,7). Não percorre o interior completo do portão. |
| `test_johto_road_homes.py --ptbr` | Seis visitas com retorno, incluindo as duas casas do lago em (15,5) e (39,42). |
| `test_silver.py` | 386 comandos da Rota 28 ao cume e de volta, 13 capturas de tela. |
| `test_silver_rooms.py` | 383 comandos pelas salas laterais, 26 capturas de tela. |
| `test_olivine_ferry.py` | Seis cenários de viagem, bloqueios, acesso e cancelamento. Não valida um navio explorável. |

As pastas locais `.build/region-pilots/johto`, `johto-interiors` e `johto-interiors-filtered` contêm apenas a área inicial de New Bark, a Rota 29, o portão e, em uma delas, WorldHub. A busca com `git log --all --name-only` por `map.json` e `map.bin` sob os nomes do parque, porto de Olivine, S.S. Aqua, lago e Mt. Silver não encontrou as variantes ausentes. O manifesto descreve os arquivos sem incluir os layouts binários. As três issues permanecem com pendências.
