# Capturas e acesso aos lendários

O teste de encontros compilados no mGBA gerou as 386 espécies em 3.415 entradas ativas e verificou a trava dos 21 lendários e míticos antes da Liga nas tabelas selvagens. O teste iniciou uma batalha com Mew. Ele prepara o estado de pós-jogo e os encontros, sem percorrer todos os terrenos nem capturar as 386 espécies em um save. Consulte as [probabilidades por mapa](../ENCOUNTERS.md).

A referência é o modo Normal sem Randomizer. No Hardcore, a primeira oportunidade válida de cada área limita as capturas. No Randomizer, a espécie sorteada pode mudar.

| Espécies | Evento fixo | Condição ou limite |
|---|---|---|
| Articuno, Zapdos, Moltres | Seafoam Islands B4F, Power Plant e Mt. Ember | Eventos de Kanto e Sevii |
| Mewtwo | Cerulean Cave B1F | Pós-jogo |
| Mew | Ausente | 1% em Lost Cave, sala 10, Five Island |
| Raikou, Entei, Suicune | Burned Tower B1F | Os três compartilham uma área de captura |
| Ho-Oh, Lugia | Bell Tower e Whirl Islands | Resolver o trio da Burned Tower |
| Celebi | Ilex Forest | Ouvir o rádio de Tohjo Falls após a Radio Tower |
| Regirock, Regice, Registeel | Desert Ruins, Island Cave, Ancient Tomb | Resolver o selo de cada câmara |
| Groudon, Kyogre | Cave of Origin e Seafloor Cavern | Concluir a sequência das bases |
| Rayquaza | Sky Pillar | Resolver Groudon e Kyogre |
| Latios, Latias | Mossdeep e Pacifidlog | Resolver Rayquaza |
| Jirachi | Ausente | 1% em Lost Cave, sala 14, Five Island |
| Deoxys | Birth Island | Evento exige Aurora Ticket e acesso marítimo. A alternativa é 1% na Altering Cave de Six Island, em Sevii. |

Os três encontros aleatórios destacados ocorrem após a Liga, nos níveis 85 a 90. A chance é por encontro na tabela correspondente. Há 19 espécies com eventos fixos nos scripts. O acesso normal a Birth Island não foi comprovado. Mew e Jirachi ainda precisam de eventos ligados à história.

A auditoria usa os arquivos `scripts/encounter_fixture.c` e `scripts/encounter_smoke.c` do jogo. O inventário de eventos considera os comandos `setwildbattle` e `seteventmon` dos mapas e conta espécies únicas.
