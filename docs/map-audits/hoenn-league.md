# Liga de Hoenn

A entrada em Ever Grande (18, 5) leva ao saguão, a cinco corredores, quatro
salas da Elite, à sala de Wallace e ao Hall da Fama. A [auditoria visual](hoenn-league-pixels.json)
cobre 2.326 células dos 12 mapas. Os NPCs usam sprites de campo disponíveis
no FireRed. A arte de batalha usa os retratos cadastrados no projeto.

| Adversário | Nível | Equipe na ordem de abertura |
|---|---|---|
| Sidney | 94–95 | Mightyena, Shiftry, Houndoom, Crawdaunt, Cacturne, Absol |
| Phoebe | 95–96 | Dusclops, Gengar, Sableye, Misdreavus, Shedinja, Banette |
| Glacia | 96–97 | Glalie, Jynx, Piloswine, Dewgong, Lapras, Walrein |
| Drake | 97–98 | Flygon, Altaria, Kingdra, Sceptile, Dragonite, Salamence |
| Wallace | 99–100 | Ludicolo, Kingdra, Tentacruel, Gyarados, Whiscash, Milotic |

Cada treinador ocupa a passagem norte até ser vencido. Fale com ele tendo
dois Pokémon aptos. Cada vitória usa a flag persistente do próprio treinador.
As batalhas usam a IA de duplas e o treinamento de desafios do projeto.
A vitória libera o caminho. Ainda faltam a cerimônia e o registro do título,
as revanches, o atendimento no saguão e o segundo andar de serviços.

## Testes no mGBA

Execute cada script em uma cópia compilada descartável independente com
libmgba e libpng. Os scripts alteram o código da cópia para aplicar comandos
e coletar as evidências.

- games/super-fire-red/scripts/test_hoenn_league.py percorre 284 comandos
  com os adversários já vencidos e retorna à posição inicial (18, 6).
- games/super-fire-red/scripts/test_hoenn_league_battles.py inicia em Ever
  Grande com as cinco lutas disponíveis. Verifica a sequência dos IDs,
  as cinco vitórias em dupla, o percurso pelo Hall da Fama e a volta.
  Apenas na cópia de teste, a equipe do jogador recebe ataque, ataque especial
  e velocidade de 3.000, golpes de área e PP extra. O teste valida os eventos
  de batalha e a abertura das passagens. O equilíbrio segue sem validação
  com equipes de campanha.
