# Qualidade visual do Pokémon G World

O objetivo é preservar o desenho, as proporções e o estilo de cada região.
A referência para comparação é a arte original na resolução do jogo.

## Mapas e texturas

A comparação com o Emerald cobriu 7.720 blocos e 1.976.320 pixels estáticos.
Os cinco mapas mantiveram os pixels, colisões e elevações da fonte. A auditoria
compara as camadas estáticas antes da exibição no GBA. Animações, personagens,
efeitos e diferenças de brilho na tela precisam de inspeção separada.

| Mapa | Pixels conferidos | Relatório |
|---|---:|---|
| Dewford | 102.400 | [Dados](map-audits/hoenn-dewfordtown-pixels.json) |
| Route 107 | 307.200 | [Dados](map-audits/hoenn-route107-pixels.json) |
| Route 108 | 307.200 | [Dados](map-audits/hoenn-route108-pixels.json) |
| Route 109 | 645.120 | [Dados](map-audits/hoenn-route109-pixels.json) |
| Slateport | 614.400 | [Dados](map-audits/hoenn-slateportcity-pixels.json) |

Para os próximos mapas, executar `scripts/audit_hoenn_layout_pixels.py` antes
de alterar cores. Inspecionar as bordas em movimento e comparar vários quadros
de água, flores e reflexos. Conferir também se a prioridade das camadas permite
passar atrás de árvores, placas e telhados sem cortar a cabeça do personagem.

## Sprites

A [auditoria de 13 sprites](map-audits/pilot-sprites.json) mede a distância entre
as cores originais e as quatro paletas compartilhadas de NPCs. Antes das correções, a ordem inicial
de revisão por erro quadrático médio RGB é Twin (1.868,94), Silver (1.163,46),
as duas versões de Vigoroth (1.012,11) e a mãe de Johto (808,22).
Essa medida ajuda a escolher onde olhar primeiro. Ela não mede a legibilidade
dos olhos, contornos e sombras.

1. Comparar cada pose com a fonte em tamanho nativo e ampliada em 4× com
   vizinho mais próximo. Manter o índice transparente, a silhueta e a duração.
2. Localizar cores distintas que viraram a mesma cor na conversão. Conferir
   primeiro os olhos, mechas, bordas de roupas e sombras.
3. Testar uma paleta específica só quando houver espaço no mapa. Conferir todos
   os NPCs simultâneos e a troca de mapa antes de aceitar a mudança.
4. Comparar caminhada, parada, viradas e poses especiais. A importação de nove
   quadros repete o primeiro no décimo. Verificar se a pose é usada na cena.

## Interface, batalhas e exibição

Conferir textos longos em PT-BR e inglês, ícones de tipo e categoria, barras de
HP e transparências durante transições. Para sprites de batalha, verificar frente,
costas, variações shiny, sombra e alinhamento com o chão em duplas.

No emulador, começar em 3× (720 × 480) ou 4× (960 × 640), com proporção 3:2,
escala inteira e vizinho mais próximo. Desligar suavização durante a comparação.
Manter a mesma configuração de correção de cor nas duas capturas. O aumento
inteiro deixa os pixels nítidos sem redesenhar a arte.

## Animações instaladas em Hoenn

O código de animação do tileset geral de Hoenn em
`src/data/tilesets/hoenn_pilot_anims.h` agora anima flores, água, espuma na areia, cachoeiras e a margem terrestre. A revisão dos índices
primários identificou três conjuntos adicionais do Emerald a verificar.

| Efeito | Índices | Células que referenciam os tiles | Mapas |
|---|---|---:|---:|
| Água | 432–461 | 15.907 | 20 |
| Espuma na areia | 464–473 | 837 | 11 |
| Cachoeira | 496–501 | 36 | 2 |

Na Route 108, 1.181 dos 1.200 blocos referenciam água. A viagem no mGBA
detectou mudanças nas quatro faixas de memória de vídeo no passo 90, durante
a travessia dessa rota. A conferência de 26 quadros em 4bpp e 160 transferências
em 512 ciclos cobre a sequência de atualização. A aparência de cada cachoeira
ainda precisa de inspeção no próprio mapa. Os números indicam referências
a tiles, sem medir quantos pixels ficam visíveis sob as camadas superiores.


## Cores restauradas em Johto

Silver, Elm e a mãe em New Bark usam as paletas próprias da referência HNS.
Cada personagem usa o banco especial em um mapa diferente. A mãe usa
`npc_blue.pal`, conforme o vínculo da referência. As quatro paletas
compartilhadas permanecem intactas.

Os 32 bytes do banco de cores de cada personagem foram conferidos no mGBA.
Nas capturas antes e depois, as diferenças ficaram dentro da área dos sprites.
Mudaram 163 pixels em Silver, 150 em Elm e 104 na mãe. As imagens locais ficam
em `games/super-fire-red/output/tests/npc-colors/`. Para novas revisões, mostrar
o mesmo enquadramento antes e depois e incluir dois instantes quando houver
animação. Verificar também a convivência com outros usuários do banco especial.
