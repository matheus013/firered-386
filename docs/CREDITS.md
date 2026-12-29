# Créditos de mapas e gráficos regionais

Recursos de terceiros usados nos pilotos de Johto e Hoenn integrados à `main`.
Pokémon e seus mapas originais pertencem aos respectivos titulares; este é um projeto de fãs,
sem afiliação oficial.

## Hoenn: Littleroot, Route 101 e interiores

- Mapas, tilesets, portas e animações: [pret/pokeemerald](https://github.com/pret/pokeemerald),
  commit `731ad5bfd6e6f265508d0efcca0ba42f9dcf5881`. Convertidos para o FireRed por
  `scripts/convert_hoenn_*.py`, `scripts/prepare_hoenn_*.py` e `scripts/install_hoenn_interiors.py`.

## Johto: New Bark Town, Route 29 e interiores

Fonte: [resetes12/HNS_modern](https://github.com/resetes12/HNS_modern), commit
`bf25b6ecd23c009b899da570d62a210f35e01809` (Heart & Soul "Modern"). Mapas, tilesets, portas e
animações instalados por `scripts/install_johto_pilot.py`. Créditos conforme o README dessa fonte:

- **Heart & Soul**: Lil Dill (direção); TixoRebel, InfiniteBacon42, Exclsior, Phantonomy, DaniRainbow
  (desenvolvimento). Versão "Modern": resetes12.
- **Tilesets**: Crystal Advance — Kertra; Ekat99; TheDeadHeroAlistair; Johto Redrawn Team.
- **Mapas e referências de mapeamento**: Crystal Advance — Kertra; Fire Gold — blackfragrant; SkidMarc25.
- **Base de código da fonte**: pokeemerald (pret), Modern Emerald (resetes12), pokeemerald-expansion.

**Licença:** o repositório HNS_modern não traz arquivo de licença (o GitHub não informa licença),
e o README só lista créditos. A importação com créditos foi decisão do mantenedor deste projeto em
07/11/2026. Se algum autor pedir remoção ou condições diferentes, os arquivos ficam isolados em
`data/tilesets/*/johto_pilot_*`, `data/layouts/Johto_*`, `data/maps/Johto_*` e
`graphics/door_anims/johto/`, e o instalador pode ser revertido.

## Sprites de personagens

Importados por `scripts/import_npc_sprite.py` e redesenhados numa paleta de moradores do FireRed;
detalhes em `docs/map-audits/pilot-sprites.json`.

- pret/pokeemerald: Twin, mãe (`EM_MOM`), `WOMAN_4`, `NINJA_BOY`, Prof. Birch e Vigoroth
  (`graphics/object_events/pics/people/` e `pics/pokemon/vigoroth.png`).
- resetes12/HNS_modern: cientista (`SCIENTIST_F`), mãe de Johto (`JOHTO_MOM`), Prof. Elm e Silver
  (`graphics/object_events/pics/people/`), mesma situação de licença dos tilesets de Johto acima.

Todas as importações estão em `scripts/import_pilot_sprites.sh`.

## História e treinador Silver

`scripts/johto_pilot_story.py` adapta os diálogos do laboratório de Elm e de Silver
em `data/maps/NewBarkTown_Lab`, `NewBarkTown` e `CherrygroveCity` do HNS_modern.
O pedido do piloto termina em criar um Pokémon: a missão do ovo/Mr. Pokémon não
é oferecida enquanto seus mapas não existem aqui. Silver batalha em New Bark,
por interação, em vez de usar o gatilho de Cherrygrove.

`scripts/import_silver_pilot.py` importa o retrato do Silver que a fonte guarda
como `graphics/trainers/front_pics/wally.png` e `palettes/wally.pal`, e os times
`sParty_Rival_{Chikorita,Cyndaquil,Totodile}5`. Mantém espécies, golpes e itens;
níveis +40 para o pós-Liga. A adaptação usa as regras de duplas e treino do
Pokémon G World. A situação de licença e os créditos são os mesmos de HNS acima.
Arquivos instalados: `graphics/trainers/front_pics/johto_silver.png`,
`graphics/trainers/palettes/johto_silver.pal` e `hack-data/region_pilot_trainers.json`.

## Acompanhantes · pacote do Merrp

A arte de campo para as famílias de Kanto, Johto e Hoenn vem da cópia local de `merrp-followers-expanded-id` fornecida pelo mantenedor. A referência é o [projeto Merrp no fork PokemonSanFran](https://github.com/PokemonSanFran/merrp/tree/88cfd9e2673e462bd1f0bee058c20443ccadda3b), derivado de [pret/pokeemerald](https://github.com/pret/pokeemerald). O [README da fonte](https://github.com/PokemonSanFran/merrp/blob/88cfd9e2673e462bd1f0bee058c20443ccadda3b/README.md) descreve o sistema inspirado em HeartGold e SoulSilver. O pacote consultado não inclui licença geral na raiz nem uma lista de artistas por espécie.

A [tabela de gráficos](https://github.com/PokemonSanFran/merrp/blob/88cfd9e2673e462bd1f0bee058c20443ccadda3b/src/data/object_events/object_event_graphics_info_followers.h) local contém as 386 constantes de espécie do G World e especifica quadros de 32 × 32 pixels, com 512 bytes por quadro em 4 bpp. As folhas de origem ficam em `graphics/object_events/pics/pokemon/`. Essa conferência mede a cobertura da fonte. A validação no jogo também precisa conferir a paleta, a direção e o alinhamento de cada família.

### Adaptação dos scripts

No Emerald, `data/scripts/follower.inc` usa funções de `src/follower_helper.c` e o efeito `FLDEFF_EMOTE`. No G World, `games/super-fire-red/src/party_follower.c` controla o acompanhante do primeiro espaço da equipe, e as interações normais do mapa têm prioridade. As reações precisam ser adaptadas às funções, aos mapas e aos diálogos em inglês e português do FireRed. A integração gráfica por si só não ativa os emotes, os golpes de campo ou as transformações do Merrp.

### Efeitos de campo

O conversor `scripts/import_merrp_effects.py` lê o pacote local e grava as folhas em uma pasta separada de compilação. A grama alta do Merrp contém cinco quadros, convertidos de uma faixa horizontal para a ordem vertical do FireRed. A opção `--arrows` reorganiza os oito quadros das setas de passagem por direção e usa branco e dourado da paleta compartilhada pelos dois protagonistas. O parâmetro `--preview efeitos.html` cria uma comparação local das folhas.

As ondas, os respingos, as bolhas subaquáticas e os brilhos pequenos já usam os mesmos pixels depois da conversão de grade. As sombras têm a mesma silhueta, mas usam índices de cor diferentes. O conversor mantém esses efeitos do FireRed e preserva as paletas compartilhadas.
