# Capturas e acesso aos lendários

O teste de encontros compilados no mGBA gerou as 386 espécies em 3.415 entradas ativas e verificou a trava dos 21 lendários e míticos antes da Liga nas tabelas selvagens. O teste iniciou uma batalha com Mew. Ele prepara o estado de pós-jogo e os encontros, sem percorrer todos os terrenos nem capturar as 386 espécies em um save. Consulte as [probabilidades por mapa](../ENCOUNTERS.md).

A referência é o modo Normal sem Randomizer. No Hardcore, a primeira oportunidade válida de cada área limita as capturas. No Randomizer, a espécie sorteada pode mudar.

| Espécies | Evento fixo | Condição ou limite |
|---|---|---|
| Articuno, Zapdos, Moltres | Seafoam Islands B4F, Power Plant e Mt. Ember | Eventos de Kanto e Sevii |
| Mewtwo | Cerulean Cave B1F | Pós-jogo |
| Mew | Faraway Island pelo diário do 3F da Pokémon Mansion | 1% em Lost Cave, sala 10, Five Island |
| Raikou, Entei, Suicune | Burned Tower B1F | Os três compartilham uma área de captura |
| Ho-Oh, Lugia | Bell Tower e Whirl Islands | Resolver o trio da Burned Tower |
| Celebi | Ilex Forest | Ouvir o rádio de Tohjo Falls após a Radio Tower |
| Regirock, Regice, Registeel | Desert Ruins, Island Cave, Ancient Tomb | Resolver o selo de cada câmara |
| Groudon, Kyogre | Cave of Origin e Seafloor Cavern | Concluir a sequência das bases |
| Rayquaza | Sky Pillar | Resolver Groudon e Kyogre |
| Latios, Latias | Mossdeep e Pacifidlog | Resolver Rayquaza |
| Jirachi | Centro Espacial de Mossdeep, 2F, após Rayquaza | 1% em Lost Cave, sala 14, Five Island |
| Deoxys | Birth Island | Evento exige Aurora Ticket e acesso marítimo. A alternativa é 1% na Altering Cave de Six Island, em Sevii. |

Os scripts cobrem 21 das 21 espécies lendárias e míticas. As alternativas selvagens de Mew, Jirachi e Deoxys permanecem disponíveis após a Liga nos níveis 85 a 90, com chance de 1% por encontro nas respectivas tabelas.

## Testes no mGBA

- Mew, nível 70. Leia o diário de 6 de fevereiro após a Liga e fale com o marinheiro à direita no porto de Slateport. Seis cenários por idioma. O percurso de ida e volta usou 188 comandos com o diário já lido.
- Jirachi, nível 70. Com Rayquaza resolvido, interaja com o cristal. Seis cenários por idioma e 63 comandos na visita ao prédio com retorno.
- Deoxys, nível 30. Após o resgate de Slateport e com o Rainbow Pass, busque o Aurora Ticket no primeiro andar do Centro Espacial. Embarque em Vermilion. Sete cenários por idioma, incluindo a viagem com bilhete preparado. O teste do triângulo começa diante da pedra e completa 11 interações. Foram testados o nocaute e, separadamente, o retorno em modo Normal com a marca de derrota preparada.

As capturas usaram Master Ball em testes instrumentados. Os trechos foram validados separadamente e a campanha completa ainda precisa de uma passagem contínua.

A auditoria usa os arquivos `scripts/encounter_fixture.c` e `scripts/encounter_smoke.c` do jogo. O inventário de eventos considera os comandos `setwildbattle` e `seteventmon` dos mapas e conta espécies únicas.
