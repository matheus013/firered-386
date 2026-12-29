# Johto · equivalências geográficas da etapa 98

Esta revisão classifica os destinos de Johto do [inventário de geografia](GEOGRAPHY.md) a partir dos arquivos `map.json`, dos eventos e do [manifesto local HNS](map-audits/johto-source.json). Uma função equivalente não garante o mesmo desenho ou os mesmos eventos. Veja também as [travessias da etapa 98](JOHTO_TRAVERSALS.md).

## Parque, porto e montanha

| Issue | Funcionamento no G World | Limites da adaptação |
|---|---|---|
| [#27](https://github.com/matheus013/pokemon-g-world/issues/27) | As duas alas do portão ligam as rotas 35 e 36 ao National Park. Há três participantes e um juiz. | A visita comum e o concurso opcional dividem um layout. Uma captura por rodada dá três Net Balls. |
| [#28](https://github.com/matheus013/pokemon-g-world/issues/28) | A ligação de Olivine com Lilycove continua pelo ferry. O porto novo passa por PortInside e SSAqua_Exterior até o navio. | O desenho das cabines segue os recursos locais. A exploração do navio é separada da viagem. |
| [#29](https://github.com/matheus013/pokemon-g-world/issues/29) | A partir do 2F do Mt. Silver, atravesse a encosta até o 3F. A área de neve liga o 3F ao cume. | O acampamento alterna a iluminação no mesmo cume. O comando de relógio do FireRed devolve zero, por isso a troca depende da escolha do jogador. |
| [#29](https://github.com/matheus013/pokemon-g-world/issues/29) | A Rota 43 chega ao Lake of Rage. Após capturar o Gyarados vermelho, saia e volte para encontrar a margem sul ampliada. | A maré baixa depende do evento de captura. Os acessos às duas casas permanecem no mesmo mapa. |

## Outros nomes do inventário

| Destino da fonte | Correspondência observada |
|---|---|
| Centros Pokémon | Azalea, Blackthorn, Cherrygrove, Cianwood, Ecruteak, Goldenrod, Olivine, Rota 32, Safari Zone Gate e Violet usam `PokemonCenter_1F`. Mt. Silver usa `MtSilver_Outside_PokemonCenter_1F`. |
| CianwoodGym, House1–3 e Shop | `CianwoodCity_Gym`, `CianwoodCity_House1` a `House3` e `CianwoodCity_Mart`. |
| Mahoganytown e MahoganyTown_Shop | A cidade usa `MahoganyTown`. A loja `MahoganyTown_Mart` contém a passagem para o B1F dos Rocket. |
| Goldenrod | A loja `GoldenrodCity_Mart` ocupa o 1F. O evento `GoldenrodLift_Select` atende 1F–5F. As escadas no 5F dão acesso ao balcão de bolas especiais do 6F. As entradas subterrâneas são North e South. |
| TrainerHill | O portão da Rota 40 conduz direto à entrada. Quatro andares ligam a entrada ao telhado. A porta do elevador no terraço permite descer ao térreo. |
| ReceptionGate e Route26North | O portão liga o norte da Rota 26 à Rota 28. Dois guias dão acesso ao portão da Rota 22 e ao 2F da Victory Road de Kanto após a Liga de Kanto e a vitória sobre Silver. |
| WorldHub e BattleFrontier_BattleTowerLobby | A viagem regional usa o ferry. Um mapa de hub em uma cópia piloto não comprova destino ativo na campanha. O lobby de Ecruteak oferece treino e avaliação de esforço e amizade. Não há torneio interno. |

## Evidências históricas no mGBA · etapa 97

Execute cada script em `games/super-fire-red/scripts` com uma cópia compilada descartável como primeiro argumento. Os percursos têm estados iniciais preparados e independentes.

| Script | Resultado |
|---|---|
| `test_johto_lake_park.py` | Três idas e voltas. Rota 43 (12,0) ↔ lago (28,46), Rota 35 (17,6) ↔ portão (7,13) e Rota 36 (17,20) ↔ portão (48,7). Não percorre o interior completo do portão. |
| `test_johto_road_homes.py --ptbr` | Seis visitas com retorno, incluindo as duas casas do lago em (15,5) e (39,42). |
| `test_silver.py` | 386 comandos da Rota 28 ao cume e de volta, 13 capturas de tela. |
| `test_silver_rooms.py` | 383 comandos pelas salas laterais, 26 capturas de tela. |
| `test_olivine_ferry.py` | Seis cenários de viagem, bloqueios, acesso e cancelamento. Não valida um navio explorável. |

O manifesto usado na etapa 97 descreve os arquivos de referência. A etapa 98 usa layouts e recursos do G World com adaptações próprias.
