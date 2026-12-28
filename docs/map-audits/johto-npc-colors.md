# Cores dos NPCs de New Bark

Silver, professor Elm e a mãe de Johto usam as cores de HNS_modern no campo.
Os nove quadros originais de cada personagem conservaram os índices de todos
os 4.608 pixels. O décimo quadro do FireRed continua repetindo o primeiro.
As quatro paletas compartilhadas do FireRed permanecem intactas.

## Referências

- [HNS_modern, gráficos de objetos](https://github.com/resetes12/HNS_modern/blob/bf25b6ecd23c009b899da570d62a210f35e01809/src/data/object_events/object_event_graphics.h)
- [HNS_modern, associação dos objetos às paletas](https://github.com/resetes12/HNS_modern/blob/bf25b6ecd23c009b899da570d62a210f35e01809/src/data/object_events/object_event_graphics_info.h)
- [FireRed, reserva dos slots de objetos](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/include/event_object_movement.h)

A tag NPC_3 da mãe aponta para npc_blue.pal no HNS. A primeira importação
usava o arquivo npc_3.pal. Para Silver, o último índice da paleta com 15 cores
foi preenchido com preto. Nenhum pixel do original usa esse índice.

## Verificação no mGBA

Em uma cópia de teste, cada caso iniciou em frente ao NPC. A captura ocorreu
após 150 quadros de campo sem fade, com as mesmas coordenadas e o mesmo
procedimento antes e depois. Os 32 bytes de cada paleta no buffer sem fade
do GBA coincidiram com o arquivo compilado. A comparação das imagens de
240 × 160 pixels encontrou mudanças somente na área do NPC.

| NPC | Origem | Mapa | Slot anterior → atual | Pixels diferentes | Retângulo alterado, limite superior exclusivo |
|---|---|---|---|---:|---|
| Silver | silver.pal | New Bark | 2 → 10 | 163 | (112, 50) a (127, 68) |
| Elm | elm.pal | Laboratório | 5 → 10 | 150 | (113, 50) a (127, 68) |
| Mãe | npc_blue.pal | Casa do jogador, 1F | 4 → 10 | 104 | (113, 52) a (127, 68) |

As capturas locais ficam em `games/super-fire-red/output/tests/npc-colors/`
com nomes `silver-before.png`, `silver-after.png`, `elm-before.png`,
`elm-after.png`, `mom-before.png` e `mom-after.png`.

O slot 10 é reservado a um NPC especial por vez. O slot 11, reservado a
reflexos, recebe a mesma paleta. Os três NPCs ficam em mapas distintos.
O teste estático verifica conflitos entre objetos declarados no mapa, o
formato das folhas, os bancos de 16 cores e o quadro repetido. Execute
`python -m unittest discover -s scripts -p test_region_npc_palettes.py -q`.
Os dois testes passaram. A comparação com as fontes HNS foi feita localmente.

Esta verificação não cobre objetos criados dinamicamente, reflexos sobre
água, todos os quadros em movimento nem uma campanha completa.
