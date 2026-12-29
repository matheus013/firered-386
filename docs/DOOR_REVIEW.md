# Revisão de portas de Johto e Hoenn · #33

Das 20 células com comportamento de porta e frente livre sem transição convencional em [Geografia](GEOGRAPHY.md), quatro usam scripts na loja de Goldenrod. Examinei as outras 16 no mGBA e comparei as coordenadas com os mapas de origem. As coordenadas começam em zero.

**Inventário inicial da etapa 97** — 11 elementos de cenário sem destino convencional na origem, duas pontas de um elevador ausente e três portas de tendas acessíveis por dentro do balcão. O único warp convencional omitido entre as 16 células é o do teto da Trainer Hill. Após o levantamento, a descida rápida foi implementada por script. Aperte A voltado para a porta no teto. O jogador desembarca em (17,9) sem cabine intermediária. A escada entre teto e 4F permanece cadastrada.

| Caso | Local e célula | Captura e comportamento observado | Interpretação |
|---|---|---|---|
| 1 | Rota 34 (23,50) | Galpão azul junto ao mar, bloqueado | Fachada. A creche tem entrada própria em (33,31) no G World. |
| 2 | Ecruteak (57,25) | Casa de telhado vermelho, bloqueada | Fachada. O destino Battle Tower Lobby da origem ficava em (39,46), fora desta célula. |
| 3 | Rota 38 (34,41) | Casa de telhado vermelho, bloqueada | Fachada. O portão de Ecruteak fica em (43,16). |
| 4–9 | Olivine (2,15), (6,15), (10,15), (27,15), (31,15), (35,15) | Seis armazéns cinzentos, bloqueados | Fachadas. Os três acessos residenciais originais ficam em (27,24), (31,24) e (19,36). |
| 10–11 | Casa do Bill em Goldenrod (3,3) e (10,3) | Duas cápsulas de laboratório, bloqueadas | Equipamentos de cenário. A única transição na origem é a saída da casa. |
| 12 | Trainer Hill, entrada (17,8) | Elevador fechado | Ponto de chegada do script do elevador original. Não há warp comum nesta célula na origem. |
| 13 | Trainer Hill, teto (15,5) | Elevador fechado à direita das escadas | A origem leva ao interior do elevador. O G World faz a descida direta. |
| 14–16 | Tendas de Fallarbor, Verdanturf e Slateport (6,1), nessa ordem | O personagem pisa na soleira e volta ao salão | Porta sem colisão. O catálogo Emerald só registra duas saídas à cidade por salão. O quiz do G World fica com o NPC. Rever a colisão caso o recinto continue fechado. |

Antes das adaptações, nenhuma das 16 posições apresentou uma troca de mapa ao pressionar ↑ e A. A classificação de cenário indica ausência de warp na origem e de evento no ponto instalado. Não prova que o jogador consiga chegar a todas as posições iniciais em uma campanha, especialmente atrás dos balcões das tendas.

## Etapa 98

Duas fachadas do levantamento agora têm destinos próprios do G World. Em Ecruteak, a porta do caso 2 abre o lobby de treino. Em Olivine, a porta do caso 8 entra no porto. A posição do lobby mudou em relação à referência para preservar a entrada do Centro Pokémon.

## Reprodução

Em uma cópia descartável compilada, a partir de `games/super-fire-red`, rode `python3 -B scripts/probe_regional_doors.py /tmp/geo97` substituindo o caminho pelo da cópia. O teste posiciona o jogador ao sul de cada célula, segura ↑ por 24 quadros, envia A no quadro 50 e registra a posição no quadro 220. Nas tendas também exige o retorno com ↓. As capturas locais ficam em `unbound-doors/sea-caseN-step20.png`, com N de 1 a 16.

Resultado do teste pontual no mGBA para GBA — 16/16 comportamentos reproduzidos. Os casos 2 e 8 entraram no lobby e no porto, respectivamente, e voltaram à rua. Os outros dez entre os 12 primeiros permaneceram ao sul da célula. No caso 13 o teste exige chegada ao térreo. Os três últimos pisaram e voltaram. O teste documenta o estado atual. Ao abrir uma passagem, substitua o caso correspondente por travessia e retorno. Não houve teste de campanha ou de PC neste levantamento.

## Referências

- [Catálogo de Johto](map-audits/johto-source.json) e [mapas do HNS_modern na revisão auditada](https://github.com/resetes12/HNS_modern/tree/bf25b6ecd23c009b899da570d62a210f35e01809/data/maps).
- [Destino do elevador no teto](https://github.com/resetes12/HNS_modern/blob/bf25b6ecd23c009b899da570d62a210f35e01809/data/maps/TrainerHill_Roof/map.json) e [desembarque por script](https://github.com/resetes12/HNS_modern/blob/bf25b6ecd23c009b899da570d62a210f35e01809/data/maps/TrainerHill_Elevator/scripts.inc).
- [Catálogo de Hoenn](map-audits/hoenn-source.json) e [mapas do pokeemerald na revisão auditada](https://github.com/pret/pokeemerald/tree/731ad5bfd6e6f265508d0efcca0ba42f9dcf5881/data/maps).
