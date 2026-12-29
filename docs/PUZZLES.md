# Enigmas e travessias de Johto e Hoenn

O catálogo distingue um mapa com evento de um enigma resolvido. O [teste de cobertura](../scripts/test_puzzle_catalog.py) lê os mapas locais, confere a ligação dos eventos aos scripts de jogo e verifica as referências da tabela. Para reproduzir, execute `python scripts/test_puzzle_catalog.py` na raiz. Os testes indicados nas tabelas ficam em [scripts do jogo](../games/super-fire-red/scripts), com o nome `test_<referência>.py`. Rodar o catálogo não executa o emulador.

## Verificação da etapa 100

O catálogo cobre 49 pontos em Johto e Hoenn. A referência de cada linha permite localizar o teste associado. Há 128 mapas subterrâneos, 74 com eventos e 54 com passagens. Os testes de colisão cobrem os 31 mapas com objetos novos. A auditoria deixa os interiores de Kanto fora desta expansão.

- **Dragon’s Den.** A recusa fica registrada. Consulte o cais e volte ao ancião. Foram verificados 11 cenários de entrevista e o percurso de 230 comandos.
- **Seafloor Cavern.** A Rota 128 até a sala 9 e volta passou em 396 comandos. O teste do medidor e das duas esculturas de Lilycove passou em seis cenários por idioma. As leituras de pressão não devem adiantar a história.
- **Bases Magma e Aqua.** Nove cenários por idioma conferiram o registro e o emblema, inclusive nas etapas 14 e 19. A orientação passa da busca da caixa para a válvula e depois confirma o desfecho.
- **Testes do conjunto.** Além dos [percursos de interiores](map-audits/region-interiors.md), passaram as plataformas e os interruptores de Johto, Goldenrod, os sensores da Devon, as válvulas e os 61 cenários do teste de despachos regionais. Os testes utilizaram cópias descartáveis e estados preparados ao longo do desenvolvimento.
- **PC nativo.** Os executáveis Windows e Linux passaram nos seis testes de integração de cada plataforma, incluindo importação e recarga de uma cópia do save. Os testes dos puzzles usaram a versão GBA.

Para reproduzir a galeria, use duas cópias descartáveis de builds de GBA, uma em 55012d46 e outra atual. Rode o script atual `games/super-fire-red/scripts/interior_gallery.py` com `--capture PASTA` em cada uma. Em seguida use `--render ANTES/interior-gallery DEPOIS/interior-gallery galeria.html`. Os arquivos gerados ficam fora do Git.

## Ginásios

Estão incluídos os 16 ginásios, com os dois subsolos de Hoenn discriminados. Em Olivine, o acesso central fica livre. Os registros de percurso não implicam a existência de puzzles exclusivos em todos os edifícios.

| Mapa | Elemento conferido | Evento ou ligação | Referência |
|---|---|---|---|
| Johto_VioletCity_Gym | Interruptores | coord=2 | johto_switches |
| Johto_AzaleaTown_Gym | Plataformas | coord=12 | johto_platforms |
| Johto_GoldenrodCity_Gym | Duas passagens | coord=2 | goldenrod_gym |
| Johto_EcruteakCity_Gym | Queda fora do caminho, teste de entrada | coord=102 | johto_gyms |
| Johto_OlivineCity_Gym | Corredor central | JohtoGym_Jasmine | johto_gyms |
| Johto_CianwoodCity_Gym | Interruptores | coord=6 | johto_switches |
| Johto_MahoganyTown_Gym | Dois campos de gelo | JohtoGym_Pryce | mahogany_ice |
| Johto_BlackthornCity_Gym | Plataformas | coord=12 | johto_platforms |
| Hoenn_RustboroCity_Gym | Percurso até a líder | HoennGym_Roxanne | early_gyms |
| Hoenn_DewfordTown_Gym | Percurso até o líder | HoennGym_Brawly | early_gyms |
| Hoenn_MauvilleCity_Gym | Interruptores | coord=4 | early_gyms |
| Hoenn_LavaridgeTown_Gym_1F | Passagens de vapor | warp=26 | western_gyms |
| Hoenn_LavaridgeTown_Gym_B1F | Retorno pelo subsolo | warp=24 | western_gyms |
| Hoenn_PetalburgCity_Gym | Escolha das portas | warp=38 | western_gyms |
| Hoenn_FortreeCity_Gym | Percurso até a líder | HoennGym_Winona | western_gyms |
| Hoenn_MossdeepCity_Gym | Rede de transportes | warp=14 | eastern_gyms |
| Hoenn_SootopolisCity_Gym_1F | Acesso ao subsolo | warp=3 | eastern_gyms |
| Hoenn_SootopolisCity_Gym_B1F | Retorno e orientação | IceNotes | eastern_gyms |

## Salas, pistas e recompensas

Uma linha identifica um ponto verificável, não uma missão inteira. As quatro inscrições de Alph formam um único conjunto. O teste de Granite Cave verifica a caminhada e não a solução da pergunta sobre os ecos.

| Mapa | Elemento conferido | Evento ou ligação | Referência |
|---|---|---|---|
| Johto_Gate_RuinsOfAlph_Route32 | Primeira pista | AlphWest | alph |
| Johto_Gate_RuinsOfAlph_Route36 | Segunda pista | AlphNorth | alph |
| Johto_RuinsOfAlph_Lab | Placa e pesquisador | AlphStudy AlphTablet | slab_study |
| Johto_RuinsOfAlph_PuzzleAndRewardChambers | Passagens e quedas | coord=8 | alph_chambers |
| Johto_RuinsOfAlph_WordsRoom1 | Fragmento 1 | AlphGlyph1 | slab_study |
| Johto_RuinsOfAlph_WordsRoom2 | Fragmento 2 | AlphGlyph2 | slab_study |
| Johto_RuinsOfAlph_WordsRoom3 | Fragmento 3 | AlphGlyph3 | slab_study |
| Johto_RuinsOfAlph_WordsRoom4 | Fragmento 4 | AlphGlyph4 | slab_study |
| Johto_RuinsOfAlph_B1F | Convergência dos poços | AlphVault | alph_chambers |
| Johto_CliffEdgeCave | Três saídas | CliffNorth CliffFork CliffSouth | minor_caves |
| Johto_IcePath_1F | Travessia até Blackthorn | warp=4 | ice_path |
| Johto_DragonsDen_Cavern | Pista da corda no cais | DragonRadio_Pier | dragons_den |
| Johto_DragonsDen_Shrine | Entrevista | DragonRadio_Elder | dragon_broadcast |
| Johto_BurnedTower_1F | Queda para o subsolo | coord=1 | burned_tower |
| Hoenn_SkyPillar_4F | Quedas | coord=5 | sky_pillar |
| Hoenn_AlteringCave | Pista dos ecos | AlterEcho | minor_caves |
| Hoenn_GraniteCave_StevensRoom | Pergunta dos ecos | StoneEcho | granite_cave |
| Hoenn_ScorchedSlab | Sombra e Sun Stone | SlabStudy | slab_study |
| Hoenn_DesertRuins | Sequência das faces | Regi_REGIROCK | regi_seals |
| Hoenn_IslandCave | Sequência das faces | Regi_REGICE | regi_seals |
| Hoenn_AncientTomb | Sequência das faces | Regi_REGISTEEL | regi_seals |
| Hoenn_SealedChamber_OuterRoom | Orientação | EchoGuide | sealed_chamber |
| Hoenn_SealedChamber_InnerRoom | Sequência das três pedras | EchoRock EchoIce EchoSteel | dispatch |
| Hoenn_SeafloorCavern_Room8 | Leitura do manômetro | Seafloor_PressureGauge | seafloor_gauge |
| Hoenn_SeafloorCavern_Room9 | Válvula do fundo do mar | Seafloor_Engineer | chimney_valves |
| Hoenn_MagmaHideout_1F | Registro da carga | Magma_Log | hideout_logs |
| Hoenn_AquaHideout_1F | Caixa de cartas | Aqua_Log | hideout_logs |
| Hoenn_MagmaHideout_4F | Válvula da base | Magma_Valve | hideout_logs |
| Hoenn_RustboroCity_DevonCorp_2F | Sensores de parceria | DevonPair_Console | devon_partner |
| Hoenn_Route110_TrickHouseEntrance | Pista do labirinto | TrickHost | trick_house |
| Hoenn_Route110_TrickHousePuzzle1 | Prêmio | TrickReward | trick_reward |

## Limites

A [auditoria de interiores](map-audits/region-interiors.md) contabiliza 128 mapas subterrâneos e documenta os ensaios pontuais. A verificação estática cobre os vínculos dos eventos nesses mapas, inclusive em corredores e salas fora da tabela. Ela não determina se uma rota pode ser concluída com qualquer equipe ou estado do save. Os quebra-cabeças opcionais ainda não possuem uma contagem independente da seleção acima. A cobertura do catálogo por si só não comprova 100% de jogabilidade.
