# Diário de trabalho: Johto e Hoenn no Pokémon G World

A etapa 83 encerrou a série 0.6 na `main`. Os nomes das branches abaixo são referências históricas.

Registro cronológico de tudo o que foi feito na branch `codex/firered-johto-hoenn`:
o que mudou, por quê, como foi verificado e o que ficou pendente. O plano e os
marcos ficam em [MULTIREGION_ROADMAP.md](MULTIREGION_ROADMAP.md); este arquivo é o
histórico passo a passo. Cada entrada nova vai no fim.

## 07/11/2026 — Retomada da branch (Claude)

### Estado encontrado

- Branch `codex/firered-johto-hoenn`, 11 commits à frente de `main` (último: `9dd3784`,
  animações das flores do piloto Hoenn). Marcos M0 concluído; M1 e M2 iniciados.
- O Codex foi pausado pelo usuário antes desta retomada.
- Trabalho do Codex não commitado (17:21), primeira instalação do piloto Hoenn na engine:
  - Registro dos tilesets `gTileset_HoennPilotGeneral` (primário) e
    `gTileset_HoennPilotPetalburg` (secundário) em `src/data/tilesets/headers.h`,
    `graphics.h` e `metatiles.h`, com os arquivos em `data/tilesets/{primary,secondary}/hoenn_pilot/`.
  - Animação das flores (`src/data/tilesets/hoenn_pilot_anims.h`, incluída em `tileset_anims.c`).
  - Tabela de portas do par Hoenn (`src/data/hoenn_pilot_doors.h`, cadastrada em
    `src/data/door_tilesets.h`) e as imagens em `graphics/door_anims/hoenn/`.
  - Mapa `data/maps/Hoenn_LittlerootTown/` e layout `data/layouts/Hoenn_LittlerootTown/`,
    ainda sem registro em `layouts.json`/`map_groups.json`, com conexão para um
    `MAP_HOENN_ROUTE101` inexistente. Isso não compilaria a ROM.

### Divergência encontrada e corrigida

O `map.bin` de Littleroot instalado diferia do resultado auditado
(`.build/region-pilots/hoenn/LittlerootTown/map.bin`, SHA-1 `9f194a2a…`) em 3 células:
as portas (metatiles 0x2C8/0x2C9) tinham colisão 3 em vez de 1. Ambos os valores
bloqueiam a passagem no FireRed, mas a mudança não constava de nenhum relatório.
Restaurado o arquivo auditado, para manter a cadeia de origem verificável.

### Imagens em branco substituídas

As cinco imagens pequenas instaladas pelo Codex estavam vazias: todos os pixels com
índice 1, uma cor só. São as portas `graphics/door_anims/hoenn/{littleroot,birchs_lab}.png`
e as flores `data/tilesets/primary/hoenn_pilot/anim/Flower_{0,1,2}.png`. Na ROM, portas
e flores apareceriam como blocos de cor sólida. Os `.4bpp` auditados em `.build/region-pilots/`
estavam corretos: conferidos pixel a pixel contra o nibble baixo dos PNGs do pokeemerald.

Novo `scripts/export_region_png.py`: escreve o `.4bpp` auditado de volta como PNG indexado
de 16 cores, que a build converte com gbagfx. Reusa o decodificador de
`prepare_hoenn_doors.py`. A paleta vem do PNG original do pokeemerald só para visualização;
o gbagfx usa os índices. Comandos usados (na raiz, Windows, Pillow 13):

```bash
E=../map-references/pokeemerald; S=.build/region-pilots; G=games/super-fire-red
for n in littleroot birchs_lab; do python scripts/export_region_png.py --bin $S/hoenn-doors/$n.4bpp --width 16 --palette-from $E/graphics/door_anims/$n.png --out $G/graphics/door_anims/hoenn/$n.png; done
for i in 0 1 2; do python scripts/export_region_png.py --bin $S/hoenn-animations/Flower_$i.4bpp --width 16 --palette-from $E/data/tilesets/primary/general/anim/flower/$i.png --out $G/data/tilesets/primary/hoenn_pilot/anim/Flower_$i.png; done
```

Teste novo `scripts/test_region_png.py` (2 casos): ida e volta preserva os 16 índices e a
ordem dos tiles; largura incompatível é recusada.

### Conferência dos demais arquivos instalados

Iguais byte a byte aos resultados auditados: `metatiles.bin`, `metatile_attributes.bin` e
`tiles.png` dos tilesets primário e secundário, e as 16 paletas de cada um. Bordas
de Littleroot e Route101 também.

### Route101 e registro dos dois exteriores na engine

- `data/layouts/Hoenn_Route101/{map.bin,border.bin}` copiados de
  `.build/region-pilots/hoenn/Route101/` (SHA-1 do `map.bin`: `a8fe5c97…`).
- `data/maps/Hoenn_Route101/map.json`: metadados do Emerald (rota, ensolarado, sem
  eventos). Música `MUS_ROUTE1`, pois `MUS_ROUTE101` não existe no FireRed; Littleroot já
  usava `MUS_PALLET` pelo mesmo motivo. `show_map_name` desligado nos dois: as seções
  `MAPSEC_LITTLEROOT_TOWN`/`MAPSEC_ROUTE_101` existem, mas sem nome no FireRed.
- Conexões: Littleroot ↔ Route101 (norte/sul, deslocamento 0). A conexão
  Route101 → Oldale ficou de fora porque Oldale não foi importada; segue listada como
  fronteira pendente no plano.
- `layouts.json`: `LAYOUT_HOENN_LITTLEROOT_TOWN` e `LAYOUT_HOENN_ROUTE101` acrescentados
  no fim (IDs 0x180 e 0x181). Nenhum layout existente mudou de número.
- `map_groups.json`: grupo novo `gMapGroup_Hoenn` no fim, ou seja, grupo 43 como no
  plano. Littleroot = mapa 0, Route101 = mapa 1. **Mudança em relação ao plano:** ele
  previa Route101 como mapa 6, depois dos 5 interiores. Os interiores ainda não têm
  tilesets convertidos e não podem ser registrados; entrarão como mapas 2 em diante.
  Os dois mapas também foram acrescentados a `connections_include_order`.
- `data/event_scripts.s`: inclusão dos dois `scripts.inc` (vazios: só terreno; eventos
  do Emerald não foram importados).

### Teste na ROM, em build isolada

Novo `games/super-fire-red/scripts/test_hoenn_pilot_maps.py`. Cria uma build a partir dos
fontes em diretório temporário (`~/.cache/firered-386/hoenn-pilot-*`) e **nunca** grava
`output/firered-386-dev.gba`. Isso segue a política da branch: só builds locais de
validação, isoladas. O teste entra pelo carregador real do New Game em três casos:

1. Littleroot: grupo 43, mapa 0, layout 0x180, tilesets Hoenn; conexão norte para a
   Route101; a porta em (5,8) é o metatile 0x2C8 com comportamento de porta e colisão;
   o tile 508 da VRAM muda entre quadros (animação das flores).
2. Route101: grupo 43, mapa 1; conexão sul para Littleroot; animação das flores.
3. Pallet Town (controle): continua nos tilesets do FireRed.

Também confere que os `.4bpp` gerados pela build a partir dos PNGs são iguais aos
auditados, e que os `map.bin`/`border.bin` instalados são iguais aos do staging.
Capturas de tela em `output/tests/hoenn-pilot-maps/` (fora do Git): Littleroot mostra as
duas casas, caixas de correio, flores e o telhado do laboratório; Route101 mostra árvores,
o desnível, a grama alta e a placa.

Problemas do próprio teste, resolvidos durante o trabalho:

- O New Game travava em todos os mapas, inclusive Pallet: `NewGameInitData` copia o nome
  do rival, e num save em branco o nome não tem terminador (EOS = 0xFF; a RAM vem zerada),
  então a cópia invade a memória. Os outros testes de ROM definem os nomes antes; este
  agora também. Não afeta o jogo normal, que sempre passa pela tela de nomes.
- A posição salva está em coordenadas do mapa, sem o deslocamento `MAP_OFFSET` (7).

Reprodução (WSL/Linux, na raiz): `python3 games/super-fire-red/scripts/test_hoenn_pilot_maps.py`.

### Outras verificações

- 25 testes de conversão de regiões (`python -m unittest discover -s scripts -p "test_*region*.py"`): OK.
- `scripts/test_field_door_native.py` (portas, ASan/UBSan): OK.
- ROM publicada intacta: `output/firered-386-dev.gba` continua com o SHA-1 da
  v0.5.0-preview.6 (`78db88d4…`).

### Ainda não verificado / pendente

- Andar de um mapa para o outro pela conexão, em jogo. O teste confere a conexão nos
  dados carregados, mas não atravessa a fronteira.
- Abrir as portas: não há warps, porque os interiores não foram importados. (Resolvido na entrada seguinte.)
- Encontros na grama alta da Route101: não há tabela em `wild_encounters.json`, então
  hoje não aparecem Pokémon.
- Mapa regional, Fly e nome do local para as seções Hoenn (marco M5).
- Build nativa para PC com os mapas novos.
- O piloto de Johto (New Bark/Route29) ainda não foi instalado na engine.

## 07/11/2026 — Interiores de Littleroot (Claude)

Pedido do usuário: seguir com os interiores Hoenn. Os cinco mapas do plano foram
convertidos, instalados e ligados às portas de Littleroot: casa do Brendan 1F/2F,
casa da May 1F/2F e laboratório do Prof. Birch.

### Tilesets: conversão com empacotamento

Novo `scripts/convert_hoenn_interiors.py`, que reusa as funções de conversão do Codex
(`convert_hoenn_graphics.py`, `region_tilesets.py`, `normalize_region_layers.py`).
Converte três tilesets do Emerald:

| Emerald | FireRed | Situação |
|---|---|---|
| `gTileset_Building` (primário) | `gTileset_HoennPilotBuilding` | 2 metatiles usados; tiles com o mesmo número (512 cabem em 640) |
| `gTileset_BrendansMaysHouse` (secundário) | `gTileset_HoennPilotBrendansMaysHouse` | 149 metatiles; 480 tiles na fonte, **211 empacotados** |
| `gTileset_Lab` (secundário) | `gTileset_HoennPilotLab` | 67 metatiles; 512 tiles na fonte, **138 empacotados** |

**Por que empacotar:** o FireRed tem 640 tiles primários e só 384 livres para o secundário.
O deslocamento simples usado nos exteriores (512 → 640) jogaria 49 tiles da casa e 84 do
laboratório para além do tile 1023, fora da VRAM. O conversor guarda só os tiles que os
metatiles usados referenciam, na ordem original, e renumera as referências.
Paletas secundárias 6–11 → 7–12, como nos exteriores. Foram comparados 111.616 pixels
(cor e transparência, com espelhamentos) contra as folhas originais: nenhuma diferença.
Sem animações: o callback do Building anima a TV nos tiles 496–499 (conferido em
`pokeemerald/src/tileset_anims.c`), e os metatiles usados só referenciam os tiles 0–36.
Relatório com hashes: [hoenn-interior-graphics.json](map-audits/hoenn-interior-graphics.json).

### Comportamentos sem equivalente de mesmo nome

| Emerald | FireRed | Motivo |
|---|---|---|
| `MB_TELEVISION`, `MB_REGION_MAP`, `MB_SOUTH_ARROW_WARP` | mesmo nome (0x86, 0x85, 0x65) | — |
| `MB_NON_ANIMATED_DOOR` (escadas das casas) | `MB_CAVE_DOOR` (0x60) | é o valor que `MetatileBehavior_IsNonAnimDoor` do FireRed aceita: warp ao pisar, sem animação, como no Emerald |
| `MB_IMPASSABLE_SOUTH_AND_NORTH` | **novo** `0xD2` | célula do quarto (1,4) no 2F: colisão 0, só a regra impede norte/sul. Sem ela o jogador atravessaria |
| `MB_HOLDS_SMALL/LARGE_DECORATION` | `MB_NORMAL` | espaços de decoração das bases secretas, que não existem no FireRed; a passagem fica por conta da colisão |

Mudança na engine (única desta etapa): `MB_IMPASSABLE_SOUTH_AND_NORTH 0xD2` em
`include/constants/metatile_behaviors.h` e incluído em `MetatileBehavior_IsNorthBlocked`
e `MetatileBehavior_IsSouthBlocked` (`src/metatile_behavior.c`), exatamente como no Emerald.
O FireRed define comportamentos até 0xD1 e reserva até 0xF0. Conferido: nenhum dos 73
tilesets do FireRed usa 0xD2, então Kanto não muda.

A TV e o mapa na parede respondem com os textos/telas do FireRed (o mapa mostra Kanto).

### Instalação e warps

Novo `scripts/install_hoenn_interiors.py` (idempotente; rodado duas vezes sem duplicar):

- copia os tilesets de `.build/region-pilots/hoenn-interior-graphics/` e os blocos de
  `.build/region-pilots/hoenn-interiors/<mapa>/`;
- acrescenta os símbolos C em `graphics.h`, `metatiles.h` e `headers.h`;
- cria os cinco layouts e mapas (grupo 43, mapas 2 a 6, nesta ordem: Brendan 1F, Brendan 2F,
  May 1F, May 2F, laboratório) com cabeçalhos do Emerald. Música: `MUS_LITTLEROOT` →
  `MUS_PALLET` e `MUS_BIRCH_LAB` → `MUS_OAK_LAB`, que não existem no FireRed;
- copia os warps do Emerald trocando o prefixo do destino (`MAP_LITTLEROOT_TOWN…` →
  `MAP_HOENN_LITTLEROOT_TOWN…`); recusa qualquer warp que saia do piloto. Os índices de
  warp ficam iguais aos do Emerald;
- acrescenta os três warps de porta de Littleroot.

Só terreno e warps: personagens, scripts da história e eventos de coordenada do
Emerald não foram importados.

### Teste na ROM: andar pelos warps

`test_hoenn_pilot_maps.py` foi ampliado de 3 para 10 casos, com um runner novo,
`games/super-fire-red/scripts/hoenn_pilot_smoke.c`, em que o próprio jogo escolhe
as teclas e pede capturas. Os casos novos seguram o direcional como um jogador:

| Caso | Percurso | Resultado |
|---|---|---|
| 4 | Littleroot (5,9) ↑ porta do Brendan → capacho ↓ | Brendan 1F (8,8) → Littleroot (5,9) |
| 5 | Littleroot (14,9) ↑ porta da May → capacho ↓ | May 1F (2,8) → Littleroot (14,9) |
| 6 | Littleroot (7,17) ↑ laboratório → capacho ↓ | Lab (6,12) → Littleroot (7,17) |
| 7 | Brendan 1F (8,3) ↑ escada → ↓ um passo → ↑ escada | 2F (7,2) → (7,3) → 1F (8,3) |
| 8 | May 1F (2,3) ↑ escada → ↓ → ↑ | 2F (1,2) → (1,3) → 1F (2,3) |
| 9 | Brendan 2F (1,3) segurando ↓ | continua em (1,3): a célula (1,4) bloqueia entrada pelo norte |
| 10 | Brendan 2F (2,4) ← → ↑ → ↓ → → | entra em (1,4) pelo lado; ↑ e ↓ não saem; → volta a (2,4) |

Ao sair por uma porta ou pela escada, o FireRed põe o jogador um passo fora da célula
de chegada; o teste exige as posições exatas acima. Também confere que os tilesets e
blocos instalados são iguais ao staging. Capturas em `output/tests/hoenn-pilot-maps/`:
sala com mesa e cozinha, quarto com cama, PC e console, laboratório com máquinas e
plantas, quarto da May; todos desenhados corretamente.

### Outras verificações

- 27 testes de regiões, incluindo o novo `scripts/test_region_interiors.py`
  (empacotamento preserva os tiles escolhidos e a ordem; regras usam valores válidos do FireRed): OK.
- `scripts/test_field_door_native.py`: OK.
- ROM publicada intacta: `output/firered-386-dev.gba` com o SHA-1 da v0.5.0-preview.6.

### Pendente

- Atravessar a conexão Littleroot ↔ Route101 andando (só conferida nos dados).
- Encontros na Route101; mapa regional, Fly e nomes das seções Hoenn (M5).
- Personagens e eventos dos interiores (mãe, assistente, Birch); TV e mapa usam os textos do FireRed.
- Build nativa para PC com os mapas novos.
- Piloto de Johto (New Bark/Route29).

## 07/11/2026 — Piloto de Johto (Claude)

Pedido do usuário: piloto de Johto. Instalados New Bark Town, Route 29 e seis interiores
(casa do jogador 1F/2F, duas casas, laboratório do Prof. Elm e o portão Route 29/46),
como grupo 44 (`gMapGroup_Johto`, mapas 0 a 7 nesta ordem: New Bark, Route 29, casa 1F,
casa 2F, casa 1, casa 2, laboratório, portão). O plano previa grupo 43, já usado por Hoenn.

### Licença: decisão do usuário

Os tilesets de Johto no HNS_modern são arte de fãs (Kertra/Crystal Advance, Ekat99,
TheDeadHeroAlistair, Johto Redrawn Team), e o repositório de origem não tem licença
(GitHub: `null`). Este repositório é **público**. Perguntei antes de importar; o usuário
escolheu **importar com créditos**. Créditos completos e situação de licença em
[CREDITS.md](CREDITS.md), com link no README. Os arquivos ficam isolados para remoção
fácil se algum autor pedir.

### Por que não houve conversão de gráficos

O HNS_modern já usa a partição do FireRed (640 tiles e metatiles primários, 7 paletas
primárias, 1024 no total). Tiles, paletas, metatiles e blocos são copiados sem mudança; o
teste confere byte a byte contra a fonte. Só os atributos (16 bits, formato Emerald) são
convertidos para os 32 bits do FireRed, com regra explícita por comportamento; metatiles
que nenhum mapa ou borda instalada usa ficam zerados. Secundários do HNS têm 13 paletas
(00–12), e só essas são declaradas.

### Instalação

Novo `scripts/install_johto_pilot.py` (idempotente; segunda execução sem duplicar).
Relatório com hashes, comportamentos e warps descartados:
[johto-pilot-install.json](map-audits/johto-pilot-install.json).

Atributos: cada comportamento recebe os bits extras (terreno e tipo de encontro) que os
próprios tilesets do FireRed mais usam para ele. Exemplos: água `0x02000415` (terreno
água, encontros na água), grama alta `0x01000202`.

| HNS | FireRed | Motivo |
|---|---|---|
| areia, água, desníveis, pedra-escada, balcão, estante, PC, TV, bloqueios, capacho, escadas do FireRed | mesmo nome | — |
| `MB_ANIMATED_DOOR` | `MB_WARP_DOOR` (0x69) | portas animadas, tabela registrada para o par New Bark |
| `MB_NON_ANIMATED_DOOR` | `MB_CAVE_DOOR` (0x60) | entrada do portão; como nos interiores Hoenn |
| `MB_SHORT_GRASS` | normal | no HNS é só efeito visual ao andar; o FireRed não tem |
| `MB_HEADBUTT_TREE` | normal | o FireRed não tem Headbutt; a árvore mantém a colisão |
| decoração, `MB_SECRET_BASE_SPOT_TREE_RIGHT` | normal | bases secretas não existem no FireRed |
| `MB_UNUSED_81`, `MB_SLOT_MACHINE` | normal | nenhum código do HNS usa esses valores |
| `MB_SIDEWAYS_STAIRS_LEFT_SIDE_TOP` | normal | o FireRed não tem escadas laterais; anda em linha reta |

Animação: o callback `TilesetAnim_JohtoGeneral` do HNS executa quatro animações; só duas
tocam tiles usados pelo piloto e foram reproduzidas com o mesmo agendamento: borda
areia/água (18 tiles a partir do 416, 8 quadros) e flores (tiles 508–511, 5 quadros).
A cachoeira não é usada; a borda terra/água está desligada no próprio HNS (`return;`).

Portas: azul (0x2CB, que no HNS reaproveita `cerulean.png`, paleta 7) e amarela
(0x309, paleta 5), formato 1x1 igual nos dois motores; cadastradas para o par
`gTileset_JohtoPilotGeneral`/`gTileset_JohtoPilotNewBarkTown` em `src/data/door_tilesets.h`.

Mapas: cabeçalhos do HNS com músicas trocadas (`MUS_HG_NEW_BARK` → `MUS_PALLET`,
`MUS_HG_ROUTE29` → `MUS_ROUTE1`, `MUS_HG_ELM_LAB` → `MUS_OAK_LAB`); o laboratório vinha
como `MAP_TYPE_NONE` e virou `MAP_TYPE_INDOOR`. Seção de mapa: `MAPSEC_NONE`, porque o
FireRed não tem seções de Johto; seções depois de Kanto cairiam na faixa de Sevii ou
mudariam IDs salvos. O jogo trata `MAPSEC_NONE` como "sem nome", igual às seções Hoenn.

Warps e conexões que saem do piloto foram descartados, e os índices restantes
renumerados em todos os mapas que apontam para eles (o warp 6 de New Bark virou 4):

- New Bark: dois warps para `WORLD_HUB` e um para `TIN_TOWER_ROOF_DAY` (áreas do HNS);
- portão: o warp para a Route 46;
- conexões: New Bark → Route 27; Route 29 → Cherrygrove e Route 46.

Mantido por fidelidade: o warp de New Bark (12,7) fica sobre um tile normal com colisão;
no HNS ele só serve de ponto de chegada da saída dos fundos do laboratório. O 2F da casa
tem um warp (1,6) que leva ao próprio 2F, também vindo do HNS.

### Teste renomeado e ampliado

`test_hoenn_pilot_maps.py` virou `test_region_pilot_maps.py` e `hoenn_pilot_smoke.c`
virou `region_pilot_smoke.c`, pois cobrem as duas regiões. 21 casos, todos aprovados:

| Caso | O que confere | Resultado |
|---|---|---|
| 1–3 | Littleroot, Route 101 e Pallet (controle), como antes | OK |
| 4–10 | portas, capachos, escadas e célula do quarto em Hoenn, como antes | OK |
| 11 | **andar** de Littleroot (10,0) para o norte e voltar | Route 101 (10,19) → Littleroot (10,0) |
| 12 | dados de New Bark: grupo 44/mapa 0, tilesets Johto, conexão oeste para a Route 29, porta azul 0x2CB, animação | OK |
| 13 | dados da Route 29: conexão leste; a entrada do portão é warp ao pisar | OK |
| 14–17 | as quatro portas de New Bark e volta pelo capacho | laboratório (6,12), casa (9,8), casas 1 e 2 (4,8) → de volta à frente de cada porta |
| 18–19 | escadas da casa do jogador (estilo FireRed: sobe andando para a direita, desce para a esquerda) | 2F (9,2) e 1F (10,2) |
| 20 | portão da Route 46 e volta | portão (7,9) → Route 29 (34,11) |
| 21 | **andar** de New Bark (0,12) para o oeste e voltar | Route 29 (69,17) → New Bark (0,12) |

O teste também confere que os arquivos Johto instalados são idênticos aos do HNS_modern
(tiles, metatiles, paletas, blocos, quadros da animação e portas). Capturas em
`output/tests/region-pilot-maps/`: New Bark com o laboratório, flores e cercas; Route 29;
laboratório com estantes; quarto com escada; portão. Todos desenhados corretamente.
Com isso, a travessia Littleroot ↔ Route 101, pendente desde a primeira entrada, foi testada.

### Outras verificações

- 27 testes de regiões: OK. `scripts/test_field_door_native.py`: OK.
- ROM publicada intacta (SHA-1 da v0.5.0-preview.6).

### Pendente

- Seções de mapa, nomes, mapa regional e Fly de Johto e Hoenn (M5).
- Encontros selvagens (Route 29 e Route 101 não têm tabelas).
- Personagens e eventos (Elm, mãe, rival) não importados.
- Fronteiras abertas: Route 27, Cherrygrove, Route 46, Oldale.
- Build nativa para PC com os mapas novos.

## 07/11/2026 — Encontros selvagens dos pilotos (Claude)

Pedido do usuário: encontros selvagens. A Route 101, a Route 29 e a água de New Bark agora
têm tabelas; Littleroot não tem (como no Emerald).

### Por que não editar `wild_encounters.json` direto

O arquivo é gerado por `balance_encounters.py`, que parte das tabelas originais do FireRed e
distribui as 386 espécies nos slots existentes. Uma edição manual quebraria o `--check` ou
sumiria na próxima geração. As tabelas dos pilotos agora vêm de um arquivo de dados próprio e
são **acrescentadas depois** da distribuição, fora dela: nenhum slot de Kanto ou Sevii mudou
(o diff de `wild_encounters.json` só acrescenta linhas), e `encounter_distribution.json`
continua idêntico.

- Novo `scripts/import_region_encounters.py`: lê as fontes fixadas e grava
  `games/super-fire-red/hack-data/region_pilot_encounters.json`, com repositório, commit,
  rótulo de origem e motivo de cada escolha. O balanceador lê esse arquivo, então o
  `--check` não depende dos checkouts externos.
- `balance_encounters.py`: acrescenta as linhas no fim e confere mapa existente, espécies
  entre as 386 e número de slots igual ao do FireRed.
- Rótulos terminam em `_Pilot` (sem "FireRed"/"LeafGreen"): o template compila nas duas
  versões, e os guias do jogador, auditorias e o planejador, que só leem linhas `*_FireRed`,
  deixam os pilotos de fora enquanto eles não são alcançáveis no jogo normal.
  `generate_guides.py --check` e `balance_encounters.py --check`: OK, guias inalterados.

| Mapa | Fonte | Tabelas | Observação |
|---|---|---|---|
| Route 101 | pokeemerald `gRoute101` | grama (taxa 20): Wurmple, Poochyena, Zigzagoon, nv. 2–3 | igual ao Emerald |
| Route 29 | HNS_modern `gRoute29` | grama (taxa 20): Pidgey, Sentret, Hoppip, Rattata, Hoothoot, nv. 2–3 | tabela do dia; o FireRed não tem dia/noite |
| New Bark | HNS_modern `gNewBarkTown` | água (taxa 7): Tentacool 25–29; pesca (taxa 30): Magikarp, Tentacool, Chinchou, Shellder, Tentacruel, Lanturn | o HNS tem 12 slots de água, todos iguais; o FireRed tem 5 |

Ficaram de fora: Rock Smash da Route 29 e de New Bark (as pedras são objetos de evento, não
importados) e a tabela de grama vazia de New Bark. Os níveis são os das fontes; o ritmo de
progressão entre regiões fica para o marco M6.

**Limitação no Hardcore:** a regra "só o primeiro encontro de cada área" usa a seção de mapa.
A Route 101 tem a sua (`MAPSEC_ROUTE_101`), mas a Route 29 e a água de New Bark usam
`MAPSEC_NONE` e contariam como uma área só. Resolve-se com as seções de Johto no M5.

### Teste na ROM

`test_region_pilot_maps.py` passou de 21 para 23 casos:

- os casos de dados agora conferem, em `gWildMonHeaders`, quais tabelas estão ligadas a cada
  mapa, a primeira espécie e a taxa de cada uma: Littleroot sem tabela; Route 101 e Route 29
  com grama; New Bark com água e pesca;
- casos 22 e 23: o jogador anda para lá e para cá na grama alta até aparecer um Pokémon e o
  teste confere espécie e nível contra a tabela. Resultado nesta execução: **Wurmple nv. 2**
  na Route 101 e **Pidgey nv. 3** na Route 29;
- para os outros casos não serem interrompidos por batalhas, o jogador começa com um Pokémon
  nv. 100 e Repel ativo (bloqueia tudo até nv. 29); nos casos de batalha, nv. 5 sem Repel.
  Antes o New Game do teste não tinha Pokémon nenhum.

Surf e pesca não foram exercitados em jogo (precisam do golpe e da vara); só a ligação das
tabelas foi conferida.

### Outras verificações

- 27 testes de regiões: OK. Planejador de desafios (WSL): carrega 2.176 fontes e nenhuma
  linha de piloto. No Windows ele falha ao ler um arquivo por codificação, com ou sem esta
  mudança (conferido com `git stash`): problema anterior, não desta etapa.
- ROM publicada intacta (SHA-1 da v0.5.0-preview.6).

### Pendente

- Seções de mapa de Johto (M5), que também separam as áreas do Hardcore.
- Rock Smash e eventos dos pilotos; Surf e pesca testados em jogo.

## 07/11/2026 — Seções de mapa dos pilotos (M5, Claude)

Pedido do usuário: seções de mapa (marco M5). Littleroot, Route 101, New Bark e Route 29
agora têm nome no jogo: aparece o nome ao entrar no mapa, o local de encontro (met location)
de um Pokémon capturado ali fica registrado com o nome certo, e o Hardcore passa a separar as
áreas. Os interiores herdam a seção da cidade, sem nome ao entrar, como nas fontes.

### Como o FireRed organiza as seções e por que a solução ficou assim

As seções são um byte, guardado no save (local de encontro de cada Pokémon e quotas do
Hardcore). O FireRed tem três faixas:

| Faixa | IDs | Situação original |
|---|---|---|
| Hoenn (`MAPSEC_LITTLEROOT_TOWN`…) | 0–87 | sem nome nem dados; existem para Pokémon trocados com Ruby/Sapphire/Emerald |
| Kanto e Sevii | 88–196 | com nome; do `MAPSEC_ONE_ISLAND` em diante o mapa regional trata como ilha |
| `MAPSEC_NONE`, `MAPSEC_COUNT` | 197, 198 | marcadores |

0xFD–0xFF são reservados (ovo, troca, encontro especial), então só cabem 56 seções novas.

- **Hoenn:** nomeadas as seções que já existem, com os mesmos IDs do Emerald. Seções novas
  no fim não caberiam para a Hoenn inteira. Novo campo `hoenn_name` no
  `region_map_sections.json` (LITTLEROOT TOWN, ROUTE 101), nova tabela `sHoennMapNames` gerada
  pelos templates, e `GetMapName` passou a usá-la. No resumo do Pokémon, o nome Hoenn só vale
  para Pokémon encontrados no FireRed/LeafGreen: trocas de Ruby/Sapphire/Emerald continuam com
  o texto original ("trade").
- **Johto:** `MAPSEC_NEW_BARK_TOWN` (197) e `MAPSEC_ROUTE_29` (198) acrescentadas **depois** da
  última seção do FireRed; nenhum ID existente mudou (Pallet continua 88). `MAPSEC_NONE` passou
  a 199. Novo `JOHTO_MAPSEC_START`. Regra registrada no template: nunca inserir seções antes
  delas, para não mudar locais de encontro já salvos. Johto inteira cabe nos 56 IDs livres.
  Os nomes são os mesmos do HNS, então `install_johto_pilot.py` agora copia a seção e a
  opção de nome da fonte.
- `show_map_name` ligado nos exteriores (Littleroot, Route 101, New Bark, Route 29), como no
  Emerald e no HNS; interiores e portão sem nome ao entrar, também como nas fontes.

### Mapa da cidade (Town Map) e Fly: travamento corrigido

Abrir o mapa da cidade ou o Fly num mapa piloto não era seguro:

- seções Hoenn (antes de Kanto) geravam índice negativo nas tabelas do mapa regional;
- `MAPSEC_NONE` (Johto antes desta etapa) tinha largura 0 e dividia por zero;
- seções Johto no fim da lista cairiam na faixa "Sevii", e a busca em `sSeviiMapsecs`, num
  `while` sem saída, nunca terminaria.

Correção em `src/region_map.c`: novo `IsMapsecOnRegionMaps` (Kanto até antes de Johto). Fora
disso, o mapa abre em Kanto com o cursor em Pallet Town, sem tocar as tabelas fora dos limites.
A tabela de destinos do Fly ganhou entradas para as seções Johto, só para ficar nos limites:
como Johto ainda não tem célula no mapa regional, o Fly nunca as oferece. Mapa regional
próprio de Hoenn/Johto precisa de gráficos novos e fica para depois.

### Teste na ROM

`test_region_pilot_maps.py` passou de 23 para 26 casos, todos aprovados:

- os casos de dados conferem ID da seção, nome (`GetMapNameGeneric`), opção de nome ao entrar e
  o local de encontro gravado num Pokémon criado no mapa: LITTLEROOT TOWN (0), ROUTE 101 (16),
  NEW BARK TOWN (197), ROUTE 29 (198) e PALLET TOWN (88, controle);
- casos 24–26: abrem o mapa da cidade como o item faz (escurece, limpa o campo, abre) em
  Littleroot, New Bark e Pallet, e exigem que ele abra e o jogo continue rodando. Capturas:
  mapa de Kanto com o cursor em Pallet nos três;
- as capturas dos casos de dados mostram a placa "LITTLEROOT TOWN" e "NEW BARK TOWN" ao entrar.

### Outras verificações

- 27 testes de regiões, `balance_encounters.py --check` e `generate_guides.py --check`: OK.
- ROM publicada intacta (SHA-1 da v0.5.0-preview.6).

### Não verificado / pendente

- A tela de resumo não foi aberta no teste: o texto do local de encontro de um Pokémon de
  Littleroot foi conferido pela regra do código, não pela tela.
- Mapa regional próprio de Hoenn e Johto, Fly e pontos de cura (resto do M5).
- Build nativa para PC com estas mudanças.
- Limitação do Hardcore registrada na etapa de encontros (Route 29 e New Bark como uma área
  só): **resolvida**, agora são seções diferentes.

## 08/11/2026 — Eventos dos pilotos, fase 1: ambiente (Claude)

Pedido do usuário: **todos** os eventos, com sprites importados do Emerald e do HNS quando o
FireRed não tiver. Codex pausado. "Todos" foi dividido em fases para não misturar coisas de
natureza diferente:

1. **Ambiente (esta entrada):** placas, moradores com suas falas, estantes/PCs/máquinas, item,
   árvore de Cut e a máquina de cura do laboratório do Elm.
2. **Personagens principais:** mães, Birch, Elm, rivais, Silver (e seus sprites).
3. **História:** caminhão, resgate do Birch, escolha de iniciais, batalhas de rival. Mexe na
   progressão do FireRed e vai precisar de decisões do usuário.

### Sprites

Regra: se o FireRed tem o mesmo tipo de personagem (Fat Man, Boy, Youngster, Lass, Woman 1–3,
Old Man, Little Boy, Scientist, Policeman, árvore de Cut, Poké Ball), usa o do FireRed; senão,
importa. Nesta fase foram importados dois:

| Sprite | Fonte | Paleta do FireRed | Erro de cor |
|---|---|---|---|
| `OBJ_EVENT_GFX_TWIN` (152) | pokeemerald `twin.png` | `NPC_WHITE` | maior distância 92 |
| `OBJ_EVENT_GFX_SCIENTIST_F` (153) | HNS_modern `scientist_f.png` | `NPC_PINK` | maior distância 48 |

Novo `scripts/import_npc_sprite.py`. O FireRed desenha moradores com 4 paletas fixas (azul,
rosa, verde, branca) e só um espaço de paleta especial por mapa; o próprio FireRed redesenhou o
Brendan de Ruby/Sapphire na paleta branca. O importador faz o mesmo: escolhe a paleta com menor
erro e leva cada cor à mais próxima, com o erro registrado em
[pilot-sprites.json](map-audits/pilot-sprites.json). Comparação lado a lado:
[pilot-sprites.png](map-audits/pilot-sprites.png). A cientista ficou quase idêntica; a Twin
perdeu o vermelho do laço e o amarelo do vestido (ficaram puxados para o marrom), porque nenhuma
das quatro paletas tem esses tons. Folhas de 9 quadros ganham um 10º (cópia do 0), porque a
tabela de animação do FireRed usa o quadro 9 (levantar a mão). IDs de sprite: o FireRed tinha
152 e reserva até 239; foram acrescentados no fim.

### Eventos

Novo `scripts/install_pilot_events.py` (idempotente): 77 eventos em 12 mapas, com relatório em
[pilot-events.json](map-audits/pilot-events.json) (origem, sprite, texto e motivo de cada um).

- **Textos copiados das fontes**, conferidos contra o charmap do FireRed (aspas curvas e
  `{UP_ARROW}` existem). Rótulos com o prefixo do mapa (`Hoenn_…`, `Johto_…`), porque o HNS reusa
  os rótulos do laboratório do Emerald e haveria conflito.
- **Ramos fixados** onde o script original depende da história, escolhendo o que faz sentido
  para quem chega de fora: Twin "boa sorte" (pós-aventura); assistente do Birch "o PROF. está em
  trabalho de campo" (o Birch só entra na fase 2); Fat Man e Lass de New Bark em falas neutras;
  velho e garoto da Route 29 nas falas do dia; ajudantes do Elm "sempre ocupados" e "salve o jogo".
- Personagens que o original esconde durante a introdução (vizinha, menino da Route 101,
  assistente do Elm) ficam sempre visíveis.
- **Potion** da Route 29: `finditem` com a flag nova `FLAG_HIDE_JOHTO_ROUTE29_POTION`, apelido de
  `FLAG_0x077` (sem uso no FireRed nem no hack). **Árvore de Cut:** script do próprio FireRed.
  **Máquina de cura** do Elm: com Pokémon recebido, cura a equipe (fanfarra e
  `HealPlayerParty`); sem, mostra o texto da máquina, como no HNS.
- Ficaram para as fases 2 e 3: placas "casa de {PLAYER}" e caixas de correio do jogador (dependem
  de quem é o jogador), PC e relógio do quarto (gênero e relógio de tempo real), Poké Balls dos
  iniciais, presente de dia da semana da Tuscany, árvore de berry e Pokémon andando do HNS.
- `install_hoenn_interiors.py` e `install_johto_pilot.py` agora preservam eventos e
  `scripts.inc` existentes ao serem executados de novo.

### Tradução PT-BR

Novo `scripts/region_pilot_ptbr.py` gera `hack-data/localization/region_pilot_ptbr.json`:
38 traduções revisadas para os 45 textos (os outros são só nomes de lugar, iguais em PT). A
chave em inglês é lida do próprio `scripts.inc`, para nunca divergir do que o jogo mostra.
`generate_locale.py` passou a ler esse arquivo e a tratá-lo como fala de mapa (quebra de linha
automática). Termos seguem as traduções existentes: CENTRO POKéMON, SALVAR, nomes de lugar em
inglês, PROF. Resultado: 8.177 entradas, 0 recusadas.

### Teste na ROM

`test_region_pilot_maps.py` passou de 26 para **107 casos**, todos aprovados. Os 81 novos
falam de verdade com cada evento: o jogador nasce numa célula livre ao lado (do outro lado do
balcão, no caso do guarda do portão), os outros personagens ficam congelados até o A, ele vira
para o evento, aperta A e o teste lê o texto mostrado (`gStringVar4`):

- 75 textos iguais aos da fonte;
- Potion vai para a mochila e a flag é marcada;
- árvore de Cut responde com o texto do FireRed;
- as duas máquinas de cura restauram a equipe (e sem Pokémon mostram o texto da máquina);
- 2 leituras em PT-BR (placa do laboratório do Birch e a Lass de New Bark) saem em português.

Problemas do próprio teste, resolvidos no caminho: a Twin anda e escapava antes do congelamento
(agora congela logo após o carregamento e a cada quadro até o A); o guarda do portão está atrás
de um balcão (o teste agora fala por cima do balcão, como o jogo permite); o decodificador
confundia caracteres que o charmap mapeia no mesmo byte (apóstrofo reto/curvo, `{UP_ARROW}`).

### Outras verificações

- 27 testes de regiões, `balance_encounters.py --check`, `generate_guides.py --check`: OK.
- ROM publicada intacta (SHA-1 da v0.5.0-preview.6).

### Pendente

- Fases 2 (personagens principais) e 3 (história).
- A Twin com cores aproximadas; se quiser cores exatas, dá para usar o espaço de paleta especial
  enquanto não houver outro personagem com paleta própria no mesmo mapa.

## 08/11/2026 — Eventos dos pilotos, fase 2: personagens principais (Claude)

Pedido do usuário: fase 2. Duas decisões do usuário antes de começar:

- **Famílias em Littleroot:** a May é filha do Prof. Birch, como no Emerald com jogador menino.
  Casa da May = família Birch (esposa, irmãozinho, May); casa do Brendan = família Norman
  (mãe, Vigoroths, Brendan).
- **Falas:** só falas das fontes. Personagem sem fala neutra aparece, mas não conversa.

Regra adicional, tirada das próprias fontes: entram só personagens que ficam no mapa no estado
normal do jogo original. Ficam de fora os que só existem em cenas: Norman em casa, a mãe na rua e
no quarto, os caminhões, o rival no laboratório, o Birch com o Zigzagoon, o policial do Elm.

### Personagens

| Personagem | Onde | Fala (da fonte) |
|---|---|---|
| Esposa do Birch | casa da May, 1F | "I think it's wonderful for people to travel with POKéMON…" (ramo de quem viaja) |
| Irmãozinho | casa da May, 1F | "Hi, neighbor! Do you already have your own POKéMON?" |
| May | quarto da May | "POKéMON fully restored! Items ready, and…" |
| Brendan | quarto do Brendan | "POKéMON fully restored… Items all packed, and…" |
| 2 Vigoroths | casa do Brendan, 1F | "Fugiiiiih!" / "Huggoh, uggo uggo…", com o grito |
| Prof. Birch | laboratório | "Countless POKéMON await you! … the itch to get out and do fieldwork again!" |
| Silver | janela do laboratório do Elm | ". . . So this is the famous Elm Pokémon Lab…" / "…What are you staring at?" |
| Amiga da mãe | casa do jogador em New Bark, 1F | "Hi, {PLAYER}! I'm visiting!…" |
| Mãe do Brendan, mãe de New Bark, Prof. Elm | — | **em silêncio**: todas as falas falam com o próprio filho ou dependem da história (ovo, telefone, Kimono Girls) |

Ajustes, todos registrados em [pilot-events.json](map-audits/pilot-events.json):

- **Assistente do Birch:** com o Birch no laboratório, a fala da fase 1 ("o PROF. está em trabalho
  de campo") virou outro ramo original dela, "o PROF. não é de trabalho de mesa", coerente com o
  Birch dizendo que quer voltar ao campo.
- **Brendan e May** ficam onde o script do quarto os põe ao carregar (`TryUpdateBrendanPos` /
  `TryUpdateMayPos`: (0,2) e (8,2), de frente para o PC). As coordenadas do `map.json` são o ponto de
  entrada da cena, em cima da escada: o primeiro teste pegou isso, o Brendan bloqueava a descida.
- **Silver:** as duas falas, o ponto de exclamação e ele virando para o jogador. O empurrão do
  original ficou de fora: os movimentos são fixos e só funcionam vindo de uma célula específica; de
  outro lado jogariam o jogador dentro de paredes.
- Brendan e May usam os sprites que o FireRed já tem (`RS_BRENDAN`, `RS_MAY`).

### Sprites importados nesta fase

`scripts/import_npc_sprite.py` agora aceita 16x16 e 32x32, um mapa de quadros (`--frames`, para a
folha de 5 quadros do Vigoroth) e paletas com menos de 16 cores (a do Silver tem 15). Todas as
importações ficam em `scripts/import_pilot_sprites.sh` (idempotente; Twin e cientista não mudaram ao
rodar de novo).

| Sprite | Fonte | Paleta | Maior distância de cor |
|---|---|---|---|
| `EM_MOM` | pokeemerald | rosa | 42 |
| `WOMAN_4` (esposa do Birch) | pokeemerald | branca | 64 |
| `NINJA_BOY` (16x16) | pokeemerald | rosa | 50 |
| `PROF_BIRCH` | pokeemerald | branca | 99 |
| `VIGOROTH_CARRYING_BOX`, `VIGOROTH_FACING_AWAY` (32x32) | pokeemerald | branca | 55 |
| `JOHTO_MOM` | HNS_modern | verde | 67 |
| `PROF_ELM` | HNS_modern | branca | 54 |
| `SILVER` | HNS_modern | azul | 46 |

Comparação lado a lado: [pilot-sprites-phase2.png](map-audits/pilot-sprites-phase2.png). Ficaram fiéis
a mãe, a esposa, o irmãozinho, o Birch, os Vigoroths e a mãe de Johto; o cabelo do Elm ficou mais
loiro e o do Silver mais escuro. São 162 sprites agora (de 239 possíveis).

### Tradução e teste

- 46 traduções revisadas para os 55 textos (os demais são nomes de lugar e gritos do Vigoroth);
  8.185 entradas, 0 recusadas.
- `test_region_pilot_maps.py`: **119 casos**, todos aprovados. 84 textos iguais aos da fonte; os 3
  personagens em silêncio não iniciam script ao apertar A; item, Cut, cura e PT-BR como antes.
- Ajuste do teste: o Vigoroth anda o tempo todo e dava um passo no mesmo quadro em que o fade-in do
  warp descongela os personagens. Na cópia de teste, `UnfreezeObjectEvents` fica sem efeito até o A;
  depois o `release` do script funciona normalmente.
- 27 testes de regiões: OK. ROM publicada intacta.

### Pendente

- Fase 3 (história): iniciais, resgate do Birch, batalhas de rival, presente da Tuscany, Poké Balls
  dos quartos e laboratórios, placas "casa de {PLAYER}", PC e relógio do quarto.
- Personagens em silêncio (mães, Elm) ganham falas quando a história da fase 3 der contexto.

## 08/11/2026 — Fase 3, passo 1: acesso pelo SEAGALLOP (Claude)

Decisões do usuário para a fase 3 (história):

- **Acesso:** navio em Vermilion depois da primeira Liga.
- **Iniciais:** um presente por região (Birch: Treecko/Torchic/Mudkip; Elm: Chikorita/Cyndaquil/Totodile).
- **Cenas:** resgate do Birch, batalhas de rival, pedido do Elm (versão reduzida) e falas das mães e
  do Elm conforme a história.

A fase 3 é entregue em passos testados: (1) acesso, (2) história de Hoenn, (3) história de Johto,
(4) mães. Este é o passo 1.

### Como funciona

O FireRed já tem a balsa SEAGALLOP (Vermilion e Sevii), com animação e tabela de destinos. Foram
acrescentados dois destinos e usado o script comum `EventScript_SailToDest`, que mostra a mensagem
de embarque do próprio FireRed e roda a animação:

- `SEAGALLOP_LITTLEROOT` (11) chega em Littleroot (11,14); `SEAGALLOP_NEW_BARK` (12) chega na margem
  de New Bark (24,13), ao lado do mar. Littleroot não tem porto; a chegada fica no centro da cidade.
- Direção da viagem (`sTravelDirectionMatrix`): Hoenn e Johto ficam a oeste de Kanto, então a ida sai
  de Vermilion para oeste e a volta para leste. A tabela passou de 11 para 13 bits por linha.
- **Vermilion:** um marinheiro novo no píer (22,30), na borda esquerda, sem bloquear o caminho do
  S.S. Anne. Fica escondido por `FLAG_HIDE_VERMILION_CITY_REGION_SAILOR` (apelido de `FLAG_0x078`, sem
  uso), que o script de entrada de Vermilion marca enquanto `FLAG_SYS_GAME_CLEAR` não estiver ligado e
  desmarca depois. Ele pergunta Littleroot (sim/não) e depois New Bark (sim/não), sem criar menus novos.
- **Volta:** um marinheiro em Littleroot (10,13) e outro em New Bark (24,12), criados pelo
  `install_pilot_events.py`, perguntam se quer voltar a Vermilion.

### Textos novos

As perguntas dos marinheiros são **textos novos** (não existem no Emerald nem no HNS); a regra "só
falas das fontes" vale para os personagens, e este é o acesso escolhido pelo usuário. As mensagens de
embarque são as do próprio FireRed. Traduções em `region_pilot_ptbr.json` (50 entradas; 8.189 no
total, 0 recusadas); a pergunta evita gênero ("agora que você venceu a LIGA POKéMON").

### Teste

`test_region_pilot_maps.py`, 127 casos, todos aprovados. Novos:

- Vermilion antes da Liga: o marinheiro não existe (A não inicia nada);
- depois da Liga: ele aparece e pergunta por Littleroot;
- viagens completas pelo SEAGALLOP: Vermilion → Littleroot (pelo menu do marinheiro), Vermilion → New
  Bark (pela balsa diretamente; a segunda pergunta exigiria responder "não" e depois "sim"),
  Littleroot → Vermilion e New Bark → Vermilion, conferindo mapa e célula de chegada.

O teste pegou um erro de posição: o marinheiro estava em (21,32), que é água sem colisão ao lado do
píer. Foi para (22,30), em cima do píer.

### Pendente

- Passos 2 (Hoenn), 3 (Johto) e 4 (mães).
- Vermilion → New Bark pelo menu (resposta "não" + "sim") não foi exercitado; a tabela de chegada foi.

## 08/11/2026 — Fase 3, passo 2: história de Hoenn (Claude)

Cenas do Emerald adaptadas aos mapas-piloto, com as falas das fontes. Novo `scripts/pilot_story.py`,
chamado pelo `install_pilot_events.py` (tipo de evento `story`).

### Estado da história

- `VAR_HOENN_STORY` (`VAR_0x4029`, sem uso no FireRed): 0 nada, 1 resgate começou, 2 inicial escolhido
  (batalha pendente, inclusive depois de desmaiar), 3 Birch resgatado, 4 May vencida.
- `VAR_HOENN_STARTER` (`VAR_0x402A`): 0 Treecko, 1 Torchic, 2 Mudkip.
- `FLAG_HIDE_HOENN_ROUTE101_RESCUE` (`FLAG_0x022`) esconde Birch, Zigzagoon e bolsa depois do resgate;
  `FLAG_HIDE_HOENN_BIRCH_LAB_BIRCH` (`FLAG_0x023`) esconde o Birch do laboratório até o resgate (marcada
  no script de entrada do laboratório conforme o estado).

### Route 101: resgate

- Gatilhos do Emerald em (10,19)/(11,19): "H-help me!", o jogador sobe 4 passos como em
  `Route101_Movement_EnterScene` e o Birch pede ajuda (`Route101_Text_PleaseHelp`). Os gatilhos de
  "Don't leave me like this!" (sul, oeste e norte) seguram o jogador enquanto o estado é 1 ou 2.
- Birch e Zigzagoon ficam correndo no lugar onde o mapa do Emerald os coloca; a perseguição em
  círculos ficou de fora.
- **Bolsa do Birch:** o FireRed não tem o seletor gráfico do Emerald (`ChooseStarter`), então a bolsa
  pergunta sim/não para Treecko, Torchic e Mudkip, em ordem. Inicial no nível 5; com o time cheio vai
  para o PC (script do próprio FireRed). Pergunta e mensagem de recebimento são **textos novos**.
- Batalha contra Zigzagoon selvagem **nível 84** (pós-Liga). O jogador luta com o próprio time. Depois,
  `Route101_Text_YouSavedMe`, tela escurece, os três somem, o time é curado e o estado vira 3.
- Sprites novos importados do Emerald: Zigzagoon (paleta branca) e bolsa do Birch (rosa).

### Laboratório e casa da May

- Assistente: `BirchAwayOnFieldwork` antes do resgate, `BirchIsntOneForDeskWork` depois.
- Birch aparece a partir do estado 3: `MightBeGoodIdeaToGoSeeRival`, e `CountlessPokemonAwait` depois
  da batalha da May. No Emerald `{RIVAL}` é o vizinho; no FireRed é o rival de Kanto, então o texto
  diz MAY.
- May no quarto: "getting ready" antes do resgate; no estado 3, `Route103_Text_MayLetsBattle`, batalha,
  `MayDefeated` e `MayTimeToHeadBack`. As falas são da Route 103 (as que citam o presente do pai); a
  batalha acontece no quarto porque a Route 103 não faz parte do piloto.

### Times da May

`hack-data/region_pilot_trainers.json`, aplicado pelo `balance_trainers.py` nos espaços sem uso
`TRAINER_MAY`, `TRAINER_MAY_2` e `TRAINER_MAY_3` (nome "MAY", retrato RS May, IA com
TRY_TO_FAINT/CHECK_VIABILITY). Times de `sParty_MayLilycove*` do Emerald, o confronto mais forte dela,
com **+55 níveis** (86–89):

| Inicial do jogador | Treinador | Time |
|---|---|---|
| Treecko | `TRAINER_MAY_2` | Tropius, Pelipper, Ludicolo, Combusken |
| Torchic | `TRAINER_MAY_3` | Tropius, Ludicolo, Slugma, Marshtomp |
| Mudkip | `TRAINER_MAY` | Tropius, Slugma, Pelipper, Grovyle |

`balance_trainers.py --check` continua passando. Os níveis são provisórios até o rebalanceamento geral.

### Traduções

11 entradas novas em `region_pilot_ptbr.json` (61 no total; 8.200 entradas geradas, 0 recusadas),
evitando gênero para o jogador.

### Teste

`test_region_pilot_maps.py`: **141 casos, todos aprovados**. Novo modo `SCENE` (aperta a direção, A, e
continua apertando A só enquanto há script, mensagem ou batalha), com time de teste forte (Mewtwo com
Psychic, estilo SET, texto rápido). Cenas verificadas:

- o gatilho inicia o resgate e o jogador termina em (10,15); o gatilho sul o devolve;
- bolsa: Treecko nível 5 entra no time, batalha contra Zigzagoon 84, vitória, estado 3, objetos escondidos;
- depois de desmaiar (estado 2) a bolsa leva direto à batalha;
- May contra cada inicial: treinador e time certos, nível do líder 86, vitória, estado 4;
- falas por estado: assistente depois do resgate, Birch (2 estados), May depois da batalha, bolsa sumida.

O caso que atravessa de Littleroot para a Route 101 agora roda com o resgate já feito.

### Pendente

- Passo 3 (Johto) e passo 4 (mães).
- Só o caminho "sim no Treecko" foi exercitado na bolsa; os outros iniciais vêm do mesmo bloco gerado.
- A May fala como se o jogador fosse iniciante ("I'll give you a taste…"); é a fala da fonte.

## 08/11/2026 — Fase 3, passo 3: levantamento (Claude, em andamento)

Ainda não há código. O que já foi apurado no HNS_modern:

- **Laboratório do Elm** (`NewBarkTown_Lab`): três POKé BALLs nas posições (8,4), (9,4) e (10,4), com
  as perguntas `ChooseChikorita`, `ChooseCyndaquil` e `ChooseTotodile`. Elas usam `{STR_VAR_2}` para a
  categoria do Pokémon (`buffermoncategory`, que o FireRed não tem).
  - Textos disponíveis: `ElmIntro`, `ElmAccepted`, `ElmRefused`, `ElmChooseAPokemon`, `ChoseStarter`,
    `ReceivedStarter`, `ShouldntTouch`, `ElmResearchAmbitions`, `AideGivePotion`, `AideGiveBalls` e
    `AideExplainBalls`.
- **Silver:** a primeira luta (Cherrygrove) usa `RivalSeen`, `SilverWin` e `RivalAfter`. Ele leva o
  inicial em vantagem: jogador com Chikorita → Silver com Cyndaquil, Cyndaquil → Totodile,
  Totodile → Chikorita.
- **Time escolhido:** o de Victory Road (`sParty_Rival_*5`, níveis 45–48, só espécies até a geração
  III). Com +40 níveis, fica entre 85 e 88. As equipes 6 e 7 usam Ursaluna Bloodmoon, que não existe
  no jogo.
- **Treinador:** as vagas sem uso `TRAINER_BRENDAN`, `_2` e `_3` (59–61) podem receber o Silver. É
  preciso importar o retrato `TRAINER_PIC_SILVER` do HNS e registrá-lo em
  `front_pic_tables.h`/`front_pic_anims.h`. A injeção do `balance_trainers.py` também precisa passar a
  aceitar retrato e classe.
- **Variáveis e flags livres:** `VAR_0x402B`/`VAR_0x402C`; `FLAG_0x024`–`0x027` e `FLAG_0x07F`
  (bolas escondidas e presentes da assistente).

## 08/11/2026 — Revisão e continuação da história de Johto (Codex)

### Estado retomado e limites da revisão

Retomada no commit `ace3a8a`, preservando os avanços registrados acima. A instalação
parcial descrita anteriormente neste chat já havia sido resolvida por outro trabalho:
15 mapas, eventos, viagens e Hoenn estavam no Git. O topo do README ainda dizia
que nenhum mapa estava instalado; foi corrigido. Revisão concentrada nas mudanças
da expansão desde `9dd3784`, nos geradores de eventos/treinadores, seções de mapas,
balsa, armazenamento dos presentes e testes. Não é uma auditoria completa de toda
a engine nem uma validação da campanha inteira.

### Elm: pedido reduzido e inicial

- `scripts/johto_pilot_story.py`, chamado pelo gerador existente de eventos:
  Elm pede ajuda para criar um Pokémon, aceita recusa e oferece as três bolas
  originais nas posições (8,4), (9,4), (10,4).
- Estado em `VAR_JOHTO_STORY` (`0x402B`): 0 não aceitou; 1 pode escolher;
  2 inicial entregue; 3 venceu Silver. `VAR_JOHTO_STARTER` (`0x402C`) registra
  Chikorita/Cyndaquil/Totodile como 0/1/2.
- Um presente de nível 5 por região. A escolha só é gravada depois do sucesso de
  `givemon`; equipe cheia envia ao PC, armazenamento completamente cheio permite
  tentar novamente. A bola escolhida desaparece (`0x024`–`0x026`), as outras não
  podem dar outro presente.
- Nova special `BufferMonCategory` reaproveita a categoria da Pokédex em STR_VAR_2,
  sem alterar VAR_RESULT. Não cria uma tabela duplicada de categorias.
- Falas originais do HNS, com PT-BR revisado. Não foi importada a missão do ovo,
  a polícia, o telefone ou um destino ainda ausente.

### Silver e correção da May

- Silver usa retrato próprio (ID 148, acrescentado ao fim), os três espaços Brendan
  sem uso e os times de Victory Road do HNS. O inicial dele tem vantagem sobre a
  escolha do jogador. Mantidos golpes/itens; níveis provisórios 85–88 (+40).
- Antes do inicial, conserva as falas na janela. Depois, interação inicia batalha;
  vitória avança para estado 3 e passa à fala posterior. Não altera o rival de Kanto.
- A revisão encontrou May fora da passagem geral de treino: a injeção tardia
  conservava batalha simples e classe genérica. O gerador agora dá a May e Silver
  classe RIVAL_LATE (depois trocada; ver revisão abaixo), batalha em dupla e
  AI_SCRIPT_DOUBLE_BATTLE, além dos filtros de golpes já usados.
- A tabela de treinadores do piloto aceita equipes com golpes/itens explícitos e
  offset por treinador; as outras 636 equipes geradas continuam no mesmo fluxo.

### Problemas encontrados nos testes

1. A expressão regular de leitura de falas podia ficar presa em retrocesso
   combinatório em scripts longos sem `msgbox`. Foi substituída por busca limitada
   a cada rótulo; teste regressivo com 200 comandos sem mensagem.
2. O driver que só apertava A não exercitava recusas. Agora detecta a janela real
   de sim/não e envia A/B; cobre Torchic, Mudkip, recusar os três e o segundo destino
   do marinheiro de Vermilion. Após recusa terminal usa B para não reabrir o NPC.
3. Dois Mewtwo de teste perderam alguns confrontos após a correção de treino/duplas.
   Isso não prova um bug de progressão: a derrota deixou o estado pendente. Foram
   separados cenários de vitória (Latios/Soul Dew preparados, só no fixture) e
   derrota (Magikarp com 1 HP), sem enfraquecer o treinador ou mudar o dano do jogo.
4. O arquivo de resultados agora começa como `running`, evitando que um resultado
   antigo aprovado seja tomado pelo resultado de uma execução interrompida.

### Validação em andamento

- 28 testes Python de regiões aprovados; geração de treinadores e localização
  consistente (`--check`). 8.217 entradas traduzidas, nenhuma recusada.
- Na execução intermediária, passaram as três escolhas do Elm, recusa, bloqueio
  antes do pedido, bloqueio de segundo presente, envio ao PC e armazenamento cheio.
- A execução final amplia a confirmação de duplas, IVs/EVs, derrota e save/reload
  real dos setores do jogo. O resultado final será registrado abaixo quando terminar.
- Tudo em cópia temporária/saídas ignoradas. Sem substituir ROM distribuída,
  publicar release ou alterar `main`. Os casos posicionam o jogador no cenário;
  continuam sem provar um percurso contínuo desde Kanto ou a campanha completa.

Reprodução, na raiz:

```powershell
python scripts/import_silver_pilot.py --source ../map-references/HNS_modern --game games/super-fire-red
python scripts/install_pilot_events.py --references ../map-references --game games/super-fire-red --report docs/map-audits/pilot-events.json
python scripts/region_pilot_ptbr.py
python games/super-fire-red/scripts/generate_locale.py
python games/super-fire-red/scripts/balance_trainers.py
python -m unittest discover -s scripts -p 'test_*region*.py' -q
```

No Ubuntu/WSL, executar na raiz `python3 games/super-fire-red/scripts/test_region_pilot_maps.py`.
Resultados e logs ficam em `games/super-fire-red/output/tests/region-pilot-maps/`.

### Resultado final desta etapa — 08/11/2026

- **162/162 casos instrumentados aprovados** em mGBA, ROM compilada em
  `/root/.cache/firered-386/region-pilot-ny_5vx21`. Resultado `status: passed`
  em `games/super-fire-red/output/tests/region-pilot-maps/results.json`;
  log completo em `games/super-fire-red/output/tests/region-story-verified.log`.
  Essas saídas são locais e ignoradas pelo Git.
- Passaram as três equipes de May e Silver, com conferência das espécies,
  nível do primeiro Pokémon, duplas, IVs 31 e soma de EVs 508 em todos os membros.
  Os cenários de vitória usam Latios preparados; contra a terceira equipe de
  Silver, dois Kyogre nível 100 com Origin Pulse/Mystic Water. Isso é preparação
  do fixture e não comprova balanceamento para uma equipe normal da campanha.
- Derrotas de May e Silver preservam o estado para nova tentativa. As três escolhas
  do Elm, recusa, bloqueios, envio ao PC e PC completamente cheio passaram.
- Save/reload usa as rotinas reais de setores: gravou, alterou os dados em RAM e
  recarregou escolha, Pokémon, flag da bola e localização. Não testa desligamento,
  menu Continue nem migração de saves antigos de usuários.
- Categoria PT-BR `FOLHA` confirmada durante a recusa do inicial. As duas escolhas
  alternativas de Hoenn, recusa de todos os iniciais e quatro viagens de balsa
  passaram. Portas, escadas, conexões, encontros e eventos anteriores passaram.
- **28 testes Python** de regiões e **2 testes C nativos** de portas aprovados;
  geradores de localização e 636 equipes consistentes em `--check`;
  `git diff --check` sem erros de whitespace.
- Sequência, equipes, golpes e itens documentados em
  [REGION_PILOT_CHALLENGES.md](REGION_PILOT_CHALLENGES.md). README e tabela do
  roadmap corrigidos para refletir os pilotos que já existem.

Pendências principais: demais eventos de história dos pilotos (incluindo mães e
presentes de assistentes), percurso contínuo sem posicionamento de teste, Continue
com save real, compatibilidade de saves antigos, mapas regionais/Fly e expansão
geográfica além dos 15 mapas. Johto/Hoenn completas e balanceamento final continuam
pendentes. Teto de nível: a decisão de 08/11 é 255, em projeto separado na `main` (ver roadmap). Nenhuma release ou main alterada.

## 08/11/2026 — Revisão do passo 3 do Codex (Claude)

Revisado o commit `2df2c07`. A ROM de teste foi refeita do zero e confirmou os 162 casos; os 28 testes
Python também passaram. O trabalho segue o levantamento: pedido reduzido do Elm, três bolas com uma
escolha só, PC cheio, recusas, save/reload e Silver com o time de Victory Road +40 (85–88), retrato
próprio e as vagas sem uso do Brendan.

**Erro corrigido:** May e Silver tinham recebido a classe `TRAINER_CLASS_RIVAL_LATE` para ativar o
treino de IVs/EVs dos desafios. Nessa classe, o texto de batalha do FireRed (`battle_message.c`) troca
o nome do treinador pelo do rival de Kanto, e a tela mostraria "RIVAL" com o nome que o jogador deu
ao rival de Kanto. Agora:

- os dois usam `TRAINER_CLASS_PKMN_TRAINER`;
- `EliteFour_IsChallenge` reconhece os seis IDs (`TRAINER_MAY*` e `TRAINER_BRENDAN*`), então o treino
  continua igual;
- o teste confere que a classe não é de rival e que o nome do oponente é MAY/SILVER, além de duplas,
  IVs 31 e EVs 508.

Resultado: **162/162 casos aprovados** com a correção.

Também mantido da revisão do Codex: May e Silver em batalha dupla, como os demais treinadores do jogo.

A nota "teto de nível 500" foi corrigida para a decisão de 08/11: 255, em projeto separado na `main`.

## 09/11/2026 — Fase 3, passo 4: mães e presentes da assistente do Elm (Claude)

Decisões do usuário: **adaptar as falas da fonte** para as mães e **incluir** os presentes da
assistente do Elm.

### Mães

- **Mãe da casa do Brendan (Hoenn):** usa o ramo `MomHealsParty` do Emerald.
  - Diz `PlayersHouse_1F_Text_YouShouldRestABit`, a tela escurece, toca a música de cura, o time é
    curado e ela se despede com `PlayersHouse_1F_Text_TakeCareHoney`.
  - Adaptação: saiu o prefixo "MOM: " e o ", honey" ("Take care, honey!" → "Take care!"). Regra
    `ADAPTATIONS` em `pilot_story.py`, aplicada só nas falas da história.
- **Mãe de New Bark (Johto):** usa a segunda página da despedida do HNS
  (`NewBarkTown_PlayersHouse_1F_Text_MomLeaving2`, "Just be careful… I'm behind you all the way!"). O
  texto é **sem alteração**, porque não chama o jogador de filho.

### Assistente do Elm

`johto_pilot_story.py`, objeto 0 do laboratório, com as falas do HNS:

- antes do inicial: `AideAlwaysBusy`;
- depois do inicial: `AideGivePotion` e uma Poção (`FLAG_GOT_JOHTO_AIDE_POTION`, `FLAG_0x027`);
- depois de vencer o Silver: `AideGiveBalls`, 5 Poké Balls e `AideExplainBalls`
  (`FLAG_GOT_JOHTO_AIDE_BALLS`, `FLAG_0x07F`);
- com a bolsa cheia, aparece a mensagem do próprio FireRed e o presente pode ser recebido depois.

No HNS a assistente vai até o jogador na saída do laboratório. Aqui ela entrega quando o jogador fala
com ela, para não depender da célula de entrada.

### Traduções

6 entradas novas (85 no total; 8.223 geradas, 0 recusadas), evitando gênero do jogador.

### Teste

`test_region_pilot_maps.py`: **167 casos, todos aprovados**. Casos novos:

- a mãe de Hoenn cura um time com 1 HP;
- assistente antes do inicial (nada);
- Poção depois do inicial;
- espera pelo Silver quando a Poção já foi entregue;
- Poké Balls depois do Silver.

Ajustes no teste:

- os casos de cura por conversa esperam 900 quadros, por causa do texto, da fanfarra e dos fades;
- o texto esperado de um NPC com ramos vem do ramo padrão (`_Busy`).

### Estado da fase 3

Os passos 1 a 4 estão concluídos. Pendências da expansão continuam no roadmap:

- mapa regional, Fly e cura;
- percurso contínuo;
- geografia completa;
- rebalanceamento geral e level cap 255.

## 09/11/2026 — M5: mapa regional e Fly, plano (Claude)

Decisões do usuário:

- **Arte original com rolagem:** a arte do Emerald (Hoenn) e do HNS (Johto) é convertida para o
  formato do mapa do FireRed, e essas páginas rolam para os lados;
- **Menu de troca do FireRed:** Hoenn e Johto entram no menu que já troca Kanto/Sevii, aparecendo só
  depois de visitar cada região.

O que o levantamento mostrou:

- **Grade e tela:** o FireRed mostra 21 colunas de mapa mais a coluna dos botões, nas células de tela
  4 a 25. A coluna 21 da grade tem os botões "trocar" (21,11) e "cancelar" (21,13). Hoenn usa 28
  colunas e Johto 25 (colunas 0–24 do HNS).
- **Origem da arte:** as fontes guardam o mapa como fundo *affine* 8bpp (tilemap 64×64 de 1 byte). A
  célula (c,r) da grade fica no tile (c+1, r+2).
- **Tamanho da arte:** Hoenn tem 233 tiles e 27 cores; Johto, 250 tiles e 18 cores. Nenhum tile passa
  de 9 cores, então cada região cabe em duas paletas de 15 cores.
- **VRAM:** o BG0 do mapa usa os tiles 0–319 (FireRed). Os tiles 512–575 recebem a animação de
  abertura (BG1) e os tiles 512–516 o fundo do modo Fly. As páginas novas ficam a partir do tile 576,
  com 448 espaços livres.
- **Rolagem em passos de célula:** a cada coluna, o buffer do BG0 é recopiado da página larga,
  mantendo os botões fixos. Cursor, ícone do jogador e ícones de Fly usam "coluna da página =
  coluna da tela + deslocamento".
- **Fly:** no FireRed o modo Fly não tem botão de troca e mostra a página da região onde o jogador
  está. Então, em Hoenn, o Fly mostra Hoenn. Littleroot e New Bark precisam de *heal locations* e de
  flags de "visitado".
- **Menu de troca:** as opções são miniaturas das regiões (`switch_map_menu.png`), não texto. Hoenn e
  Johto precisam de miniaturas próprias.

Passos:

1. conversor da arte (tiles, paletas, tilemap largo, grade de seções);
2. páginas no motor com rolagem;
3. menu de troca;
4. Fly e locais de cura;
5. teste na ROM.

### Passo 1: conversão da arte (09/11)

Novo `scripts/convert_region_map_pages.py`. Ele lê o mapa *affine* 8bpp de cada fonte e gera:

- `graphics/region_map/<região>_page_<n>.png`/`.pal`: uma folha 4bpp por paleta, com um tile por linha
  para que a numeração continue contígua sem tiles de enchimento;
- `<região>_page.bin`: tilemap de 20 linhas, com as colunas da grade mais 4 à esquerda e 5 à direita.
  Os tiles começam em 576 e as paletas em 5 (Hoenn) e 9 (Johto);
- `src/data/region_map/region_map_layout_<região>.h`: a grade de seções, com
  `REGIONMAP_<REGIÃO>_WIDTH`.

Resultado (`docs/map-audits/region-map-pages.json`):

| Região | Colunas da grade | Colunas da página | Tiles | Paletas |
|---|---:|---:|---:|---|
| Hoenn | 28 | 37 | 232 | 4 (slots 5–8) |
| Johto | 25 | 34 | 245 | 2 (slots 9–10) |

- **Cores:** todas são opacas e exatas na precisão do GBA. O índice 0 de cada paleta, que é
  transparente no hardware, fica sem uso.
- **Tiles repetidos:** são deduplicados também por espelhamento.
- **Fora da arte original:** entra o mar aberto da própria fonte.
- **Paletas de Hoenn:** são 4, porque as 27 cores não se dividem em dois grupos de 15.
- **Seções de Johto:** só New Bark e Route 29 existem no FireRed. As outras 53 seções do HNS ficam
  `MAPSEC_NONE` (a arte aparece, mas sem nome). Em Hoenn todas as seções existem no FireRed.

Teste novo: `scripts/test_region_map_pages.py` (3 casos). Ele redesenha as páginas a partir dos
arquivos gerados e compara pixel a pixel com a fonte. Também confere o limite do BG0, as paletas
livres e a grade.

### Passo 2: páginas no motor com rolagem (09/11)

Mudanças em `src/region_map.c`:

- **Novas regiões:** `REGIONMAP_HOENN` e `REGIONMAP_JOHTO`. O mapa abre na página da região onde o
  jogador está (IDs de Hoenn abaixo de `KANTO_MAPSEC_START`; os de Johto, depois de
  `JOHTO_MAPSEC_START`).
- **Abertura:** a página já abre rolada até a seção atual.
- **Tiles e paletas:** os tiles da página vão para a VRAM só quando ela aparece, porque as duas juntas
  não cabem a partir do tile 576. As paletas (5–10) carregam ao abrir.
- **Fundo:** a arte da página preenche a janela do mapa (tiles 3–26, linhas 2–19). A moldura, as
  linhas de cima e o botão "cancelar" vêm do fundo de Kanto do FireRed, como nas outras páginas.
- **Rolagem:** é uma coluna por passo, no mesmo ritmo do cursor. Ao chegar na coluna 20 indo para a
  direita, ou na coluna 0 indo para a esquerda, a página rola em vez de o cursor andar.
  - O fundo é recopiado a cada passo.
  - O ícone do jogador e os de Fly guardam a posição na página e somem quando saem da tela.
  - Start leva o cursor ao jogador e rola a página até ele.
- **Seções:** `GetSelectedMapSection` usa coluna da tela + deslocamento, e `GetPageMapSection` usa
  coluna da página.
  - As páginas não têm camada de cavernas.
  - Seções sem nome no FireRed (fora dos pilotos) não mostram nada.
- **Posição do jogador:** vem dos novos campos `hoenn_x`/`hoenn_y`/`hoenn_width`/`hoenn_height`
  (tabelas `sHoennMapSection*`) e, em Johto, de `x`/`y`. O conversor os calcula a partir da grade de
  cada página.

O conversor passou a aceitar só as seções da própria região: o HNS usa `MAPSEC_SAFARI_ZONE`, que no
FireRed é um ID de Hoenn. As paletas são gravadas em bytes com LF. O erro do `gbagfx` vinha de um CR
solto: a primeira versão escrevia CR+CR+LF. CRLF, que o pokefirered usa nas paletas, também funciona.

**Teste:** 169 casos aprovados.

- Os casos do mapa em Littleroot e New Bark agora abrem as páginas de Hoenn e Johto.
- Dois casos novos seguram a direção com o mapa aberto e conferem o tile da tela antes e depois:
  Hoenn rola de 0 para 6 e Johto de 3 para 0.
- Capturas em `docs/map-audits/region-map-hoenn-open.png`, `region-map-hoenn-scrolled.png` e
  `region-map-johto-scrolled.png`.

Ainda falta neste marco:

- Hoenn e Johto no menu de troca;
- Fly e locais de cura.

### Passos 3 e 4: menu de troca e Fly (12/11, Claude)

**Fly (passo 4):**

- **Pontos de pouso:** `heal_locations.json` ganhou `HEAL_LOCATION_LITTLEROOT_TOWN`
  (Littleroot 5,9, em frente à casa do Brendan, como no Emerald) e `HEAL_LOCATION_NEW_BARK_TOWN`
  (New Bark 20,12, em frente à casa do jogador, como no HNS). Os campos de renascimento apontam para
  a casa e a mãe de cada cidade, mas nenhum script os usa como último ponto de cura.
- **Visitado:** as flags `FLAG_WORLD_MAP_LITTLEROOT_TOWN` (`FLAG_0x8C3`) e
  `FLAG_WORLD_MAP_NEW_BARK_TOWN` (`FLAG_0x8C4`) são marcadas ao entrar na cidade, por um
  `setworldmapflag` no script de transição que o `install_pilot_events.py` gera (`WORLD_MAP_FLAGS`).
- **Mapa:** `GetMapsecType` trata as duas cidades como destinos de Fly. Os IDs de Hoenn ficam abaixo
  de `KANTO_MAPSEC_START`, então Littleroot tem uma tabela própria (`sHoennFlyDestinations`); New Bark
  usa a tabela do FireRed.
- **Limite:** como em Kanto e Sevii, o modo Fly não tem botão de troca. O jogador só voa dentro da
  região em que está; de Kanto não dá para voar para Hoenn.

**Menu de troca (passo 3):**

- **Quando aparece:** depois de visitar Littleroot ou New Bark. A partir daí o menu tem duas colunas:
  Kanto e as Sevii desbloqueadas à esquerda, Hoenn e Johto à direita. Sem nenhuma das duas visitada,
  o menu original do FireRed continua igual. O botão de troca aparece se houver Sevii ou uma dessas
  regiões.
- **Miniaturas:** 48×32 pixels, geradas pelo conversor a partir da arte de cada região
  (`switch_map_hoenn.png`, `switch_map_johto.png`), numa paleta de 15 cores compartilhada no espaço
  11. Ficam depois dos 128 tiles do menu do FireRed, com a moldura da entrada de Kanto.
- **Navegação:** ↑/↓ andam dentro da coluna. ←/→ trocam de coluna, para a mesma linha ou para a mais
  próxima desbloqueada. O destaque e as duas metades do cursor acompanham a coluna.

**Teste:** 174 casos aprovados.

- **Novos modos** `FLY` e `SWITCH`.
- **Fly:**
  - Littleroot para Littleroot (5,9);
  - New Bark para New Bark (20,12);
  - Route 101 para Littleroot: uma linha abaixo no mapa de Fly e A, pousando em (5,9).
- **Menu:** de Pallet para Hoenn (→) e de Littleroot para Johto (↓). O teste confere o tile da página
  que aparece depois da troca.
- **Problemas corrigidos no teste:**
  - um toque de seta de 8 quadros movia o cursor duas vezes, porque ele anda uma célula a cada 4
    quadros; agora o toque tem 2 quadros;
  - o bit 1024 servia ao mesmo tempo para o Kyogre do teste do Silver e para a Poção da assistente;
    a Poção passou para 4096, Littleroot visitada é 2048 e New Bark visitada 8192.
- **Capturas:** `docs/map-audits/region-map-switch-hoenn.png`, `region-map-switch-johto.png`,
  `region-map-fly-route101.png` e `region-map-fly-landed.png`.

Ainda pendente no M5:

- save/reload entre regiões;
- as demais cidades, quando a geografia crescer;
- voar entre regiões, se for desejado; hoje se vai pelo SEAGALLOP.

### Salvar e continuar entre regiões (12/11, Claude)

O teste da ROM ganhou o modo `CONTINUE`. Ele grava o save com a rotina real (`TrySavingData`), zera a
localização na RAM, recarrega (`LoadGameSave`) e entra por `CB2_ContinueSavedGame`, o mesmo caminho do
"Continuar" do menu principal. Depois confere mapa, célula e os tilesets da região.

Passaram os três casos:

- Littleroot (10,8), com os tilesets de Hoenn;
- Route 29 (34,11), com os de Johto;
- laboratório do Birch (6,8), com o tileset de interiores de Hoenn.

Ao voltar, aparece a placa com o nome do mapa, como no FireRed (`docs/map-audits/region-continue-route29.png`).
Nenhuma mudança no motor foi necessária. **177 casos aprovados.**

O teste não cobre:

- desligar o console de verdade (o save é recarregado na mesma sessão do emulador);
- a reprodução do "quest log" que o FireRed mostra antes de continuar;
- saves de versões antigas do hack.

## 12/11/2026 — M7: percurso contínuo dos pilotos (Claude)

Novo caso `JOURNEY` no teste da ROM. A única coisa que ele posiciona é o ponto de partida: Vermilion,
ao lado do marinheiro, com a Liga vencida e um time de teste forte. Daí em diante tudo acontece só
por comandos simulados:

1. barco para Littleroot;
2. Route 101: o gatilho do resgate, a bolsa (Treecko) e a batalha contra o Zigzagoon;
3. laboratório do Birch;
4. casa da May: escada até o quarto, batalha e descida;
5. barco de volta para Vermilion;
6. o marinheiro de novo: "não" para Littleroot e "sim" para New Bark;
7. laboratório do Elm: pedido, Chikorita e a Poção da assistente;
8. Silver;
9. ida à Route 29 e volta;
10. barco para Vermilion.

**Como funciona:**

- **Rotas a pé:** são calculadas em Python por busca em largura sobre a colisão e o comportamento dos
  tiles de cada mapa. A busca evita água, desníveis, balcões, warps, objetos e os gatilhos ativos.
- **Operações:** cada passo leva a célula de destino. A ROM segura a direção até chegar nela, então um
  NPC no caminho só atrasa. Ir para uma célula fora do plano é tratado como erro. Também há
  operações para virar, falar (com as perguntas marcadas para responder "não") e registrar ponto de
  controle.
- **Diálogos, batalhas e viagens:** depois de cada operação, o teste espera o campo ficar livre e vai
  apertando A, ou B nas perguntas marcadas.

**Problemas encontrados e corrigidos no teste:**

- Fora do campo (em batalha ou no barco), a rotina do teste saía mais cedo e ninguém apertava A.
- Sequências de direções às cegas desalinhavam. Agora cada passo confere a célula de destino.
- Numa saída logo depois de outra, a checagem de "trocou de mapa" usava o mapa da operação anterior.
- Quando um Pokémon desmaiava, o menu de troca abria no desmaiado e A não saía dele. Agora o teste
  aponta o cursor para um Pokémon que ainda pode lutar.
- O limite por operação subiu para 30.000 quadros (a batalha dupla do Silver é longa). O limite do
  emulador por caso subiu para 200.000 quadros.

**Resultado:** 245 operações e 13 pontos de controle conferidos, com mapa, célula, estados das duas
histórias e time. No fim, o jogador está em Vermilion (23,32) com 4 Pokémon (os dois do teste,
Treecko e Chikorita) e a flag da Poção marcada. **178 casos aprovados.** Captura final em
`docs/map-audits/region-journey-end.png`.

**O que o teste não cobre:**

- uma campanha desde o início do jogo (o ponto de partida já tem a Liga vencida);
- times normais de campanha (o time de teste é forte);
- a geografia completa de Johto e Hoenn, que ainda não existe.

## Hoenn, lote 1: Oldale, Route 102, Route 103 e Petalburg

**Mapas novos:** Oldale Town, Route 102, Route 103 e Petalburg City, ligados a partir da Route 101.
Oldale e Petalburg têm Centro Pokémon e Mart, com os interiores do FireRed (enfermeira em 7,2 e
vendedor em 2,3). A enfermeira grava o ponto de retorno de cada cidade. O Mart vende a lista do
Emerald.

- **Instalação:** `scripts/install_hoenn_batch1.py` copia os layouts preparados por
  `scripts/prepare_region_pilot.py`, registra os mapas em `gMapGroup_Hoenn` (mapas 7 a 14) e cria as
  portas animadas do Centro e do Mart em `src/data/hoenn_pilot_doors.h`. Relatório em
  `docs/map-audits/hoenn-batch1.json`.
- **Músicas provisórias:** Oldale usa a de Pewter, as rotas usam a da Route 3 e Petalburg usa a de
  Celadon.
- **Voo e mapa:** Oldale e Petalburg entram no mapa de Hoenn como destinos de Fly, com flags de mapa
  próprias (0x8C5 e 0x8C6).
- **Eventos:** NPCs, placas e itens do chão vêm do Emerald via `scripts/install_pilot_events.py`.
  Os textos têm 59 traduções para PT-BR.
- **Treinadores:** 12 treinadores das rotas 102 e 103, com os times originais e +60 níveis
  (provisório, até o rebalanceamento). Inclui a batalha dupla das gêmeas Amy e Liv.
- **Pokémon selvagens:** grama e pesca nas rotas 102 e 103, e pesca em Petalburg.

**Fica para depois:** casas, Ginásio e casa do Wally (portas fechadas), Rare Candy escondido,
árvores de berry e encontros na água (a tabela do Emerald tem outro número de vagas).

**Teste da ROM:**

- 8 caminhadas novas entre os mapas e pelas portas do Centro e do Mart;
- conversa com cada NPC, placa e item (os treinadores começam vencidos e mostram a fala pós-batalha);
- a enfermeira cura um time com 1 HP;
- o Mart abre.

**Resultado:** 234 casos aprovados (eram 178), incluindo a jornada contínua (M7) e o salvar/continuar.

**Problemas encontrados e corrigidos:**

- **Atributos dos tilesets:** só os metatiles de Littleroot e da Route 101 tinham atributos
  convertidos; os outros estavam zerados. Por isso, as portas do Centro e do Mart não abriam, e a
  água e os desníveis para leste não funcionavam. `scripts/convert_hoenn_batch1_attributes.py`
  preenche só as entradas zeradas que os mapas do lote usam. Ele usa o comportamento do Emerald e o
  valor que o próprio FireRed usa: porta, água do mar, lago, desnível para leste e topo de
  montanha. Ficaram sem comportamento: solo de berry, parede de base secreta e desníveis diagonais.
  Relatório em `docs/map-audits/hoenn-batch1-attributes.json`.
- **Célula de conversa:** o teste escolhia uma célula de água ao lado do menino do lago e da Poké
  Ball do norte de Petalburg. Agora a célula de onde o jogador fala precisa ter a mesma elevação do
  objeto.
- **Saída do Centro e do Mart:** as portas mandavam o jogador para a ponta do tapete (warp 0), e
  apertar para baixo ali não saía. Agora vão para o meio do tapete (warp 1), como no FireRed.
- **Poção da Route 102:** a checagem da Poção só lia a flag da Poção da Route 29. Agora aceita as
  duas.

## Johto, lote 1: Cherrygrove, Route 30 e Route 31

**Mapas novos:** Cherrygrove City, Route 30 e Route 31, ligados a partir da borda oeste da Route 29.
O terreno vem do HNS sem alteração, como no piloto de Johto. O tileset secundário novo
`gTileset_JohtoPilotCherrygroveCity` é copiado tal como está. Cherrygrove tem Centro Pokémon e Mart
com os interiores do FireRed: a enfermeira grava o ponto de retorno, e o Mart vende a lista de
Cherrygrove do HGSS (Poké Ball, Potion, Antidote, Paralyze Heal e Awakening). O HNS só vende Potion e
Antidote antes da Pokédex.

- **Instalação:**
  1. `scripts/install_johto_pilot.py` agora inclui os três exteriores (mapas 8 a 10 de
     `gMapGroup_Johto`), as regras de água (lago, água rasa, água funda de interior e seta para
     oeste) e a porta deslizante do Centro e do Mart (metatile 0x062, tabela própria para o par
     Johto General + Cherrygrove).
  2. Depois dele, `scripts/install_johto_batch1.py` repõe as duas portas de Cherrygrove (no meio do
     tapete), cria os interiores (mapas 11 e 12) e registra a heal location em (47,8), a flag de mapa
     `FLAG_WORLD_MAP_CHERRYGROVE_CITY` (0x8C7) e o destino de Fly. Relatório em
     `docs/map-audits/johto-batch1.json`.
- **Mapa da região:** as seções `MAPSEC_CHERRYGROVE_CITY`, `MAPSEC_ROUTE_30` e `MAPSEC_ROUTE_31`
  entram no fim da lista. `scripts/convert_region_map_pages.py` regenerou a grade de Johto, então
  essas três áreas agora têm nome na página.
- **Músicas provisórias:** Cherrygrove usa a de Vermilion, e as Routes 30 e 31 usam a da Route 24.
- **Eventos (`scripts/install_pilot_events.py`):**
  - NPCs e placas;
  - o pescador dá a Mystic Water uma vez (com a pergunta do original);
  - Poké Ball e Antidote no chão da Route 31;
  - duas árvores de Cut;
  - 27 textos traduzidos para PT-BR.
- **Treinadores:** Joey, Mikey e Don (Route 30) e Wade (Route 31), com os times do HNS e +60 níveis
  (provisório). Ficam sem telefone e sem revanche.
- **Pokémon selvagens:** grama e água nas Routes 30 e 31, pesca na Route 31 e em Cherrygrove.

**Fica para depois:**

- o passeio do Guide Gent e a batalha do Silver em Cherrygrove;
- a luta encenada do Joey, a ligação do Elm e a entrega da carta do Kenya;
- casas, casa do Mr. Pokémon, Dark Cave e portão de Violet (portas fechadas);
- os Pokémon de cenário e as árvores de berry;
- a pesca da Route 30 (12 vagas no HNS, 10 no FireRed) e a água de Cherrygrove (12 vagas diferentes).

**Teste da ROM:**

- 5 caminhadas novas: Route 29 → Cherrygrove, Cherrygrove → Route 30, Route 30 → Route 31, e as
  portas do Centro e do Mart;
- conversas com todos os eventos novos;
- a checagem das seções de mapa cobre as três seções novas.

**Problemas encontrados e corrigidos:**

- **Tileset de Cherrygrove fora da build:** na reexecução, o `install_johto_pilot.py` não anexava
  os tilesets novos (só escrevia na primeira vez). Agora ele anexa cada tileset que ainda falta.
- **Checagem da Route 29:** a Route 29 agora tem duas conexões. A primeira registrada é a de
  Cherrygrove, a oeste. A ida até New Bark continua coberta pelo caso 21.
- **Água do HNS:** a checagem do importador recusava qualquer tabela de água que não tivesse cinco
  vagas iguais. Agora só recusa quando cortar as vagas mudaria a tabela.

**Resultado:** 263 casos aprovados (eram 234).

## Batalhas dos treinadores dos lotes 1

Até aqui o teste só conferia a fala que os treinadores novos dizem depois de vencidos. Agora há um
caso de batalha para cada treinador dos dois lotes, exceto os nadadores, que ficam na água e
precisam de Surf. São 14 casos: a batalha dupla de Amy e Liv conta uma vez.

- **Como funciona:** cada caso começa com só aquele treinador ainda não vencido
  (`gPilotFreshTrainer`). O jogador fica na mesma célula das conversas e usa o Pokémon forte do
  teste. O teste aperta A durante a apresentação, a batalha e a fala final.
- **O que é conferido:**
  - o oponente certo, com o time e o nível de origem (+60);
  - o nome e se a batalha é simples ou dupla;
  - a vitória;
  - a flag do treinador marcada depois.

**Problemas encontrados e corrigidos no teste:**

- Treinadores que veem o jogador assim que ele chega começam o script sozinhos. O campo nunca ficava
  livre, e o caso parava no texto de apresentação. Agora, se um script já está rodando, a cena passa
  direto para a fase de apertar A.
- O resultado guarda só 8 letras do nome ("AMY & LI"). A comparação agora usa os 8 primeiros
  caracteres.

**Resultado:** 277 casos aprovados (eram 263), com as 14 batalhas vencidas e as flags marcadas.

## Johto, lote 2: Violet City

**Mapas novos:** Violet City e o portão entre a Route 31 e Violet. Como no HGSS, a borda entre os dois
mapas é só cenário, e a passagem é pelo portão. O secundário `gTileset_JohtoPilotVioletCity` vem do
HNS sem alteração. O arquivo `bellchime_12.pal` ficou de fora: é uma paleta de animação que não
entra no tileset. Violet tem Centro Pokémon e Mart com os interiores do FireRed. O Mart vende a lista
do HGSS (Poké Ball, Potion, Escape Rope, Antidote, Paralyze Heal, Awakening, X Defend, X Attack e
X Speed), sem a Flower Mail, que o FireRed não tem. Violet também ganhou destino de Fly, heal location
em (39,46) e a flag `FLAG_WORLD_MAP_VIOLET_CITY` (0x8C8).

- **`install_johto_pilot.py`:**
  - inclui Violet e o portão (mapas 13 e 14);
  - ganhou a regra da seta para leste;
  - a porta deslizante agora tem uma tabela por par de tilesets (Cherrygrove e Violet).
- **`install_johto_batch1.py`:** passou a tratar cidades numa lista (`TOWNS`). As portas do
  Centro e do Mart entram depois dos warps que o instalador do piloto mantém, como o do portão.
- **Eventos:**
  - quatro moradores e a placa do Ginásio;
  - Pecha Berry, Hyper Potion e Rare Candy no chão;
  - uma árvore de Cut;
  - o policial e a moça do portão;
  - 7 textos traduzidos para PT-BR.
- **Pokémon selvagens:** só pesca. A tabela de grama do HNS está vazia, e a de água tem 12 vagas.

**Fica para depois:**

- o passeio do Earl até a Escola de Treinadores;
- a Kimono Girl e a ligação do Elm;
- o Ginásio do Falkner, a Sprout Tower, a escola e as casas (portas fechadas);
- as Routes 32 e 36.

**Problema encontrado e corrigido:** o `install_johto_pilot.py` reescrevia a lista do grupo de
Johto inteira, e isso tirava os interiores de Cherrygrove (mapas 11 e 12). Agora ele mantém a ordem
existente e só acrescenta os mapas novos, então os números dos mapas não mudam entre lotes.

**Problemas encontrados no teste e corrigidos:**

- **Tela preta nas derrotas da May e do Silver:** a configuração do teste nunca definia o
  último ponto de cura (no jogo normal, o quarto do jogador faz isso). No "blackout", o FireRed
  procura esse ponto na tabela de heal locations e, sem o BUGFIX, lê fora dela quando não o acha.
  Antes, o lixo lido funcionava por acaso. Com a heal location de Violet, a tabela mudou e o jogador
  ia para lugar nenhum. O teste agora chama `SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN)`.
  Achei a causa com um runner de diagnóstico que roda um caso só, com capturas a cada 1.500 quadros.
- **Célula de conversa:** o menino de Violet tem elevação 0 ("qualquer") no HNS, e o filtro de
  elevação não agia. O teste escolhia a água abaixo dele. Agora, para objetos com elevação 0, vale a
  elevação do tile onde eles estão.

**Teste da ROM:**

- Route 31 → portão → Violet, ida e volta;
- as portas do Centro e do Mart;
- conversas com os eventos novos;
- a checagem das seções de mapa inclui Violet.

**Resultado:** 294 casos aprovados (eram 277).

## Johto, lote 3: Route 32

**Mapa novo:** a Route 32, ao sul de Violet City, com o tileset secundário
`gTileset_JohtoPilotRoute32` copiado do HNS sem alteração. O Centro Pokémon do fim da rota, junto à
Union Cave, usa o interior do FireRed: a enfermeira grava o ponto de retorno, e a heal location fica
em (25,85). Assim como nos Centros de rota do FireRed e no HGSS, ele não vira destino de Fly. A seção
`MAPSEC_ROUTE_32` entrou no mapa da região.

- **`install_johto_pilot.py`:**
  - inclui a Route 32 (mapa 17);
  - ganhou a regra `MB_MOUNTAIN_TERRAIN` → terreno normal (no HNS ela só escolhe o fundo da
    batalha);
  - registrou a porta deslizante para o par Johto General + Route 32.
- **`install_johto_batch1.py`:** aceita um lugar só com Centro (sem Mart, sem flag de mapa e sem
  Fly) e uma seção de mapa explícita.
- **Treinadores (8):** Albert, Liz, Roland, Ralph, Henry, Justin, Gordon e Peter, com os times do HNS
  e +60 níveis (provisório). IDs 759 a 766, `NUM_TRAINERS` = 767. O limite `MAX_TRAINERS_COUNT` é 768,
  então o próximo lote com treinadores vai precisar aumentá-lo.
- **Eventos:**
  - o homem da Miracle Seed: no HNS ela vem por um gatilho de passo, depois da Sprout Tower, do Ginásio
    e do ovo; aqui ele dá a semente ao conversar;
  - o homem do TM05 (Roar);
  - quatro itens no chão (Super Potion, duas Great Balls e Potion);
  - duas árvores de Cut e três placas;
  - o vendedor de Slowpoketail: um tipo novo de evento, `offer`, que faz a pergunta e responde
    conforme o sim ou o não;
  - 34 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca (tabelas de dia do HNS).

**Fica para depois:**

- a Frieda: o presente depende do dia da semana, e o FireRed não tem relógio;
- o portão das Ruínas de Alph e a Union Cave (fechados);
- a ligação para a Route 33.

**Teste da ROM:**

- Violet → Route 32, ida e volta;
- a porta do Centro;
- conversas com os eventos novos;
- uma batalha com cada um dos 8 treinadores novos (pelo mesmo mecanismo do lote anterior);
- a checagem das seções de mapa inclui a Route 32.

**Problemas encontrados no teste e corrigidos:**

- **Poção da Route 32:** a checagem de Poção agora também lê `FLAG_HIDE_JOHTO_ROUTE32_POTION`.
- **Batalha do Henry sem fim:** os casos de batalha usavam a configuração 128, um Latios que começa
  com Dragon Pulse. Neste hack o Marill é do tipo Fada e ignora Dragon Pulse, e o teste sempre escolhe
  o primeiro golpe. Os PP acabavam e a batalha nunca terminava (o runner de diagnóstico mostrou a
  sequência). Trocar pelo Mewtwo com Psychic também não serviu, porque o Poochyena do Calvin é do tipo Noturno e
  é imune. O Kyogre com Origin Pulse também falhou: o Poliwag do Henry tem Water Absorb, o Kyogre gastou
  os PP, usou Struggle, desmaiou pelo recuo e o teste travou no menu de troca. Agora o Mewtwo usa
  Ice Beam nos casos de batalha de rota. Gelo não tem imunidade de tipo, e nenhuma habilidade desses
  times o anula.
  Como a batalha dupla de Amy e Liv precisa de dois Pokémon, o Mewtwo é copiado para o segundo espaço
  (antes, quem fazia isso era a configuração 128).

**Resultado:** 325 casos aprovados (eram 294), com as 22 batalhas de rota vencidas.

## Johto, lote 4: Union Cave (1º andar), Route 33 e Azalea Town

**Limite de treinadores.** A Route 32 deixou `NUM_TRAINERS` em 767, perto do limite de 768. Esse
limite não dá para subir sem custo: as flags de sistema começam logo depois das de treinador
(`SYS_FLAGS = TRAINER_FLAGS_END + 1`). Subir o limite mudaria a posição de todas elas (insígnias,
mapas visitados, Pokédex…) e aumentaria o bloco de save, o que quebra saves existentes. Por decisão
do usuário, os próximos treinadores de geografia ocupam as vagas que o FireRed não usa: sobras de
Ruby/Sapphire como Aqua Grunt e RS Beauty, com time vazio (`DUMMY_TRAINER_MON`) e que nenhum script
usa. Havia 82 dessas vagas.

- **`hack-data/region_pilot_trainers.json`:** cada treinador desses tem o campo `"slot"`.
- **`balance_trainers.py`:** troca o time vazio da vaga pelo time de origem e reescreve a entrada
  dela (classe, imagem, nome).
- **`opponents.h`:** dá um apelido para cada um, por exemplo
  `#define TRAINER_JOHTO_ANTHONY TRAINER_AQUA_GRUNT_M`.
- **Resultado:** `MAX_TRAINERS_COUNT` continua 768, e o layout de flags do save não muda. Restam 76
  vagas.

**Mapas novos:**

- **Union Cave 1F:** liga a Route 32 à Route 33. O B1F e o B2F ficam fechados.
- **Route 33.**
- **Azalea Town:** com Centro Pokémon e Mart do FireRed, Fly, heal location em (31,16) e a flag
  `FLAG_WORLD_MAP_AZALEA_TOWN` (0x8C9).

Sem a caverna, a Route 33 e Azalea ficariam inalcançáveis a pé. Os dois mapas usam o tileset
primário Johto South, que no HNS tem a mesma animação do Johto General. A tabela de portas agora
registra o par certo (Johto South + Azalea). Regras novas de behavior: `MB_LADDER` (a entrada do
Slowpoke Well, cujo warp foi removido) e `MB_CAVE` (chão de caverna com encontros, como no FireRed).
A música da caverna é a de Mt. Moon.

- **Treinadores (6, todos em vagas reaproveitadas):**
  - Anthony, na Route 33;
  - Daniel e Russell (Hikers), na caverna;
  - Bill e Ray (Firebreathers, na classe Burglar do FireRed, que usa Pokémon de fogo);
  - Larry (Pokémaniac).
- **Eventos:**
  - quatro itens na caverna (Potion, Awakening, Great Ball e X Attack);
  - a moça da Route 33;
  - três moradores e seis placas em Azalea;
  - 28 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama na Route 33; grama, água e pesca na caverna. Em Azalea o HNS só tem
  Rock Smash, que ficou de fora.

**Fica para depois:**

- a Team Rocket no Slowpoke Well e no Ginásio, o Silver, o Kurt e a GS Ball;
- os Slowpoke sem cauda (o FireRed não tem esse sprite);
- os subsolos da Union Cave;
- a casa do Kurt, o Ginásio do Bugsy e o portão da Ilex Forest (fechados).

**Ferramentas:**

- **`install_pilot_events.py`:** lê cada repositório de origem uma vez só. Antes, ele relia milhares
  de arquivos `.inc` para cada texto e chegou a levar mais de 100 segundos; agora leva 2.
- **Teste da ROM:**
  - entende os apelidos de treinador;
  - marca como vencidos, nos casos de conversa, também os treinadores de vaga
    (`gPilotSlotTrainers`).
  - deixa a checagem completa de Poção (item na bolsa e flag marcada) só para a Poção original
    da Route 29. As outras bolas de item passam a ser conferidas pelo início do script. Antes, cada
    lote com uma Poção no chão exigia acrescentar uma flag no teste.

**Teste da ROM, casos novos:**

- Route 32 → caverna e Route 33 → caverna, ida e volta;
- Route 33 → Azalea, ida e volta;
- as portas do Centro e do Mart;
- conversas com os eventos novos;
- uma batalha com cada um dos 6 treinadores.

**Resultado:** 358 casos aprovados (eram 325), com as 28 batalhas de rota vencidas.

## Johto, lote 5: Ilex Forest e Route 34

**Mapas novos:**

- o portão entre Azalea e a Ilex Forest;
- a Ilex Forest (Johto South + secundário `gTileset_JohtoPilotIlexForest`);
- o portão entre a Ilex Forest e a Route 34;
- a Route 34 (Johto General + secundário `gTileset_JohtoPilotGoldenrod`, que Goldenrod também vai
  usar).

Os dois portões usam os tilesets de portão que já estavam instalados. Os warps entre esses mapas
são mantidos pelo instalador, porque todos agora fazem parte da instalação. Em Azalea, o portão
virou o warp 0, e as portas do Centro e do Mart foram renumeradas junto com os interiores.

- **Regra nova:** `MB_FOOTPRINTS` → `MB_SAND`. O FireRed não tem esse behavior, mas a areia deixa
  as mesmas pegadas.
- **Música:** a da Route 34 é a da Route 11.
- **Seções:** `MAPSEC_ILEX_FOREST` e `MAPSEC_ROUTE_34` entraram no mapa de Johto.
- **Treinadores (10, em vagas reaproveitadas):**
  - Wayne, na floresta;
  - Samuel, Ian, Todd, Gina, Keith, Brandon, e as irmãs Irene, Jenn e Kate, na Route 34.
  - O Keith é policial e no HNS só aparece à noite. Aqui ele fica sempre, como Cooltrainer, porque
    o FireRed não tem a classe de policial nem relógio.
- **Eventos:**
  - sete itens (TM11 Sunny Day, Full Heal, Ether, duas Super Potions, Soft Sand e Rare Candy);
  - uma árvore de Cut;
  - moradores dos portões e da floresta;
  - o santuário e as placas;
  - 39 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca na floresta e na Route 34.

**Fica para depois:**

- a caça ao Farfetch'd (o Mestre do Carvão e o aprendiz), o Kurt, a Celebi e a Kimono Girl;
- o tutor de Headbutt;
- a Creche da Route 34 (a do FireRed fica em Four Island).

**Teste:**

- As batalhas de rota agora usam Seismic Toss: dano fixo igual ao nível, sem tabela de tipos.
  Contra times com fantasma, usam Night Shade (a escolha é pelos tipos em `species_info.h`). Um
  golpe com tipo sempre encontrava alguma imunidade ou resistência forte; por exemplo, o Cloyster e o
  Shellder da Kate resistem muito a Ice Beam.
- Caminhadas: Azalea → portão → Ilex Forest, e as entradas do portão norte pelos dois lados.

**Resultado:** 399 casos aprovados (eram 358), com as 38 batalhas de rota vencidas.

## Johto, lote 6: Goldenrod City

**Mapa novo:** Goldenrod City, ligada a pé pelo norte da Route 34. Usa o tileset secundário de
Goldenrod, já instalado com a Route 34, e a música de Celadon.

- **Centro Pokémon:** usa o interior do FireRed. A heal location fica em (28,37), a flag é
  `FLAG_WORLD_MAP_GOLDENROD_CITY` (0x8CA), e a cidade é destino de Fly.
- **Loja de Departamentos:** a porta leva ao layout de Mart do FireRed, com a lista do 2º andar do
  HGSS (Poké/Great/Ultra Ball, Potions até Hyper, Revive, curas de status, Escape Rope, Repel e Super
  Repel). É um substituto de um andar só para a loja de cinco andares. A porta dela é a de ginásio do
  Johto (metatile 0x15B), com a animação `johtogym.png` do HNS registrada para o par Johto General +
  Goldenrod.
- **Regra nova:** `MB_UNUSED_BRIDGE` → terreno normal. No HNS ela só libera encontros na água sob a
  ponte, e Goldenrod tem um tile assim.
- **Eventos:**
  - nove moradores, nos ramos posteriores à saída da Team Rocket (e, no caso do montanhista, o ramo
    de dia);
  - dez placas e a lata de lixo;
  - 19 textos traduzidos para PT-BR.
- **Pokémon selvagens:** nenhum (o HNS só tem Rock Smash em Goldenrod).

**Fica para depois:**

- a Team Rocket e o espião dela;
- o Ginásio da Whitney, a Torre de Rádio, a estação, o Game Corner, o Subterrâneo, a casa do Bill,
  a floricultura e a loja de bicicletas (portas fechadas);
- o tutor de golpes por fichas;
- a Route 35.

**Teste:** Route 34 → Goldenrod, ida e volta, e as portas do Centro e da loja.

**Resultado:** 424 casos aprovados (eram 399).

## Johto, lote 7: Routes 35 e 36

**Mapas novos:**

- o portão entre Goldenrod e a Route 35;
- a Route 35;
- o portão do National Park, que liga as Routes 35 e 36 (o parque fica fechado);
- a Route 36, que se liga a pé a Violet City pelo oeste.

Agora Johto forma um anel completo: New Bark → Cherrygrove → Violet → Union Cave → Azalea → Ilex →
Goldenrod → Route 35 → Route 36 → Violet. Em Goldenrod, os warps do portão entram primeiro, e as
portas do Centro e da loja foram renumeradas junto com os interiores.

- **Treinadores (11, em vagas):**
  - Kim, Bryan, Brooke, Elliot, Ivan, Walt, Irwin, Dirk e Arnie, na Route 35;
  - Mark e Alan, na Route 36.
  - O Walt (Firebreather) usa a classe Burglar do FireRed, e o policial Dirk usa a classe
    Cooltrainer.
- **Vagas reservadas:** as que têm nome de líder, Elite Four, campeão ou rival de Hoenn (Roxanne,
  Sidney, Wally…) ficam reservadas para os ginásios de Hoenn. Restam 38 vagas livres fora delas.
- **Eventos:**
  - três itens (TM39 Rock Tomb, Nugget no lugar da Big Nugget, que o FireRed não tem, e Paralyze
    Heal);
  - uma árvore de Cut;
  - moradores dos portões e da Route 36, nos ramos posteriores ao Sudowoodo;
  - placas;
  - 46 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca na Route 35, e grama na Route 36.

**Fica para depois:**

- a missão do Kenya (Randy);
- o Concurso de Captura de Insetos e o National Park;
- o Arthur (presente por dia da semana);
- o Sudowoodo e a Route 37;
- o portão das Ruínas de Alph.

**Teste:** as entradas dos dois portões pelos dois lados e a travessia Violet ↔ Route 36.

**Problema encontrado no teste e corrigido:** um Mewtwo sem treino de EVs perdeu para o Yanma e o
Venonat do Arnie (nível 78, com golpes de inseto). Depois, o menu de troca abriu no Pokémon
desmaiado e a cena ficou parada nele. As batalhas de rota agora usam um Snorlax com treino completo,
que só leva dano superefetivo de Lutador. Além disso, a cena aponta o cursor do menu de troca para um
Pokémon saudável, como a jornada contínua já fazia.

**Resultado:** 469 casos aprovados (eram 424), com as 49 batalhas de rota vencidas.

## Hoenn: correção visual do lote 1 e lote 2 (Route 104, Petalburg Woods e Rustboro)

**Defeito encontrado no lote 1.** O tileset primário de Hoenn (General) só tinha 32 metatiles
preenchidos: os que Littleroot e a Route 101 usam. O `convert_hoenn_graphics.py` foi feito só para o
piloto e zerava o resto. Por isso, Oldale, as Routes 102 e 103 e Petalburg mostravam blocos cinza e
pretos onde usavam outros metatiles. Uma captura de Oldale tirada com o runner de diagnóstico
confirmou. O teste da ROM não pegava o problema, porque confere movimento e eventos, não a imagem.
Havia também um segundo defeito, no `convert_hoenn_batch1_attributes.py`: ele pulava os metatiles de
comportamento normal e, com isso, o tipo de camada deles. Copas de árvore e telhados que cobrem o
jogador ficavam com a camada errada.

- **`scripts/convert_hoenn_tilesets.py` (novo):** converte todos os metatiles de um par do Emerald
  (General + secundário), com o mesmo remapeamento de tiles (512 → 640) e de paletas (6 → 7). Cada
  quadrante é desenhado antes e depois da conversão e comparado pixel a pixel (335.872 comparações
  no par Petalburg e 441.344 no Rustboro).
  - Os metatiles que já estavam instalados saíram idênticos. Agora estão preenchidos 504 do General
    e 130 do Petalburg; os que continuam vazios também são vazios no Emerald.
  - Um secundário que não cabe nos 384 tiles do FireRed é compactado nos tiles que os metatiles
    usam. É o caso do Rustboro: 276 de 512.
- **`convert_hoenn_batch1_attributes.py`:**
  - grava o tipo de camada também nos metatiles normais (16 entradas corrigidas no lote 1);
  - ganhou o modo `--batch 2`, com regras novas: grama alta, desníveis para sul e oeste, areia,
    poça, portas sem animação, setas de warp e a água sob a ponte da Route 104.

**Lote 2: mapas novos:**

- a Route 104, ligada a Petalburg pelo oeste;
- a Petalburg Woods, com os warps de ida e volta para a Route 104 renumerados;
- Rustboro City, ao norte.

Os três usam o par General + `gTileset_HoennPilotRustboro`. O `scripts/install_hoenn_batch2.py`
recalcula as conexões de todos os exteriores de Hoenn instalados, então Petalburg ganhou a ligação
com a Route 104.

- **Rustboro:** Centro Pokémon e Mart com os interiores do FireRed. O Mart vende a lista expandida
  do Emerald. A heal location fica em (16,39), a flag é `FLAG_WORLD_MAP_RUSTBORO_CITY` (0x8CB), e a
  cidade é destino de Fly. As portas do Centro e do Mart foram registradas para o par General +
  Rustboro.
- **Treinadores (9, em vagas reaproveitadas):**
  - Haley, Ivan, a dupla Gina e Mia (batalha dupla), Winston, Cindy, Billy e Darian, na Route 104;
  - Lyle e James, na floresta.
- **Eventos:**
  - nove itens e três árvores de Cut;
  - os moradores de Rustboro e da Route 104;
  - as placas;
  - 66 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca na Route 104, e grama na floresta.

**Fica para depois:**

- a May/o Brendan e o Mr. Briney;
- a Team Aqua e o funcionário da Devon (na floresta e em Rustboro);
- os presentes de berry e a florista da White Herb;
- os itens escondidos;
- o Ginásio da Roxanne, a Devon, a escola, as casas e o túnel (fechados);
- as animações de tiles do Rustboro.

**Teste:**

- Petalburg ↔ Route 104 e Route 104 ↔ Rustboro;
- as duas entradas da floresta;
- as portas de Rustboro;
- conversas com os eventos novos e uma batalha com cada treinador novo.

**Resultado:** 543 casos aprovados (eram 469), com as 58 batalhas de rota vencidas. Capturas tiradas com o runner de diagnóstico confirmam Oldale e a Route 102 sem blocos vazios, e Rustboro e a Route 104 desenhadas corretamente.

## Johto, lote 8: Route 37 e Ecruteak City

**Mapas novos:**

- a Route 37, ao norte da Route 36 (Johto General + secundário de Ecruteak);
- Ecruteak City, primeiro mapa com o primário Johto NorthWest, que no HNS usa a mesma animação do
  Johto General.

O Sudowoodo não foi instalado, então a passagem entre as Routes 36 e 37 fica livre. A Route 37 e
Ecruteak se ligam pelas setas de warp do HNS. A regra nova é `MB_NORTH_ARROW_WARP`.

- **Ecruteak:** Centro Pokémon e Mart do FireRed, com a lista de Ecruteak do HGSS. A heal location
  fica em (39,48), a flag é `FLAG_WORLD_MAP_ECRUTEAK_CITY` (0x8CC), e a cidade é destino de Fly. A
  porta deslizante foi registrada para o par NorthWest + Ecruteak.
- **Treinadores (em vagas):** a dupla Ann e Anne (batalha dupla) e o Greg.
- **Eventos:**
  - sete moradores (o pescador no ramo depois do Ampharos curado);
  - a Rare Candy;
  - cinco placas;
  - 23 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama na Route 37 e pesca em Ecruteak (a água tem 12 vagas no HNS).

**Fica para depois:**

- a Sunny (presente por dia da semana) e o Silver;
- o Ginásio do Morty;
- a Burned Tower, a Tin Tower e o Teatro de Dança;
- os portões das Routes 38 e 42;
- a Bellchime Trail.

**Ferramenta:** na geração das traduções, um `\n` dentro do texto virou quebra de linha real no
arquivo. As três entradas afetadas foram reescritas.

**Resultado:** 568 casos aprovados (eram 543), com as 60 batalhas de rota vencidas.

## Hoenn, lote 3: Route 116, Rusturf Tunnel e Verdanturf Town

**Mapas novos:**

- a Route 116, a leste de Rustboro (General + Rustboro);
- o Rusturf Tunnel (General + `gTileset_HoennPilotRusturfTunnel`);
- Verdanturf Town (General + `gTileset_HoennPilotMauville`).

O túnel fica aberto, como depois da história: as duas rochas de Rock Smash que o bloqueiam são objetos
e não foram instaladas. Rustboro ganhou a ligação com a Route 116.

- **Limites do FireRed, de novo:** o secundário do Mauville não cabe em nenhum dos dois limites. São
  472 tiles referenciados (o limite é 384) e metatiles até o índice 432 (o FireRed só tem os IDs
  640–1023, ou seja, 384 metatiles secundários).
  - O `convert_hoenn_tilesets.py` ganhou a opção `--maps`. Quando o secundário não cabe, ele mantém
    só os tiles e metatiles que esses mapas usam: Verdanturf usa 107 tiles e 64 metatiles.
  - A nova ordem dos metatiles fica gravada no relatório (`metatile_order`). O instalador remapeia
    os blocos de Verdanturf direto do Emerald com ela, e o conversor de atributos usa a mesma ordem.
  - Mauville City vai precisar de uma variante própria desse secundário.
- **`install_hoenn_batch2.py`:** agora instala lotes (`--batch 2|3`). Os warps entre mapas
  instalados (Route 116 ↔ túnel ↔ Verdanturf) são renumerados.
- **`convert_hoenn_batch1_attributes.py`:**
  - modo `--batch 3`;
  - calcula os metatiles usados por tileset secundário (antes, somava os de todos os mapas do lote);
  - guarda o tipo de camada também quando a regra mapeia para "normal";
  - regras novas: `MB_CAVE`, `MB_SHORT_GRASS` (vira normal), `MB_IMPASSABLE_NORTH` e as bases
    secretas (viram normal).
- **Verdanturf:** Centro Pokémon e Mart do FireRed, com a lista do Emerald. A heal location fica em
  (16,4), a flag é `FLAG_WORLD_MAP_VERDANTURF_TOWN` (0x8CD), e a cidade é destino de Fly.
- **Treinadores (11, em vagas):** Joey, Jose, Clark, Janice, Karen, Jerry, Sarah, Dawson, Johnson e
  Devan, na Route 116, e o Mike, no túnel. Restam 16 vagas livres fora das reservadas. Os ginásios e
  as rotas seguintes vão precisar de mais, então aumentar `MAX_TRAINERS_COUNT` com migração de save
  vai virar necessário.
- **Eventos:**
  - sete itens e cinco árvores de Cut;
  - os moradores de Verdanturf, nos ramos posteriores à abertura do túnel;
  - as placas;
  - 47 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama na Route 116 e no túnel.

**Fica para depois:**

- o Mr. Briney, a Wanda e o namorado dela;
- a Team Aqua e o Peeko;
- o funcionário da Devon e o homem dos óculos;
- a Battle Tent e as casas;
- as bases secretas e os itens escondidos.

**Teste:**

- Rustboro ↔ Route 116;
- as duas entradas do túnel;
- as portas de Verdanturf;
- conversas e uma batalha com cada treinador novo.

**Resultado:** 626 casos aprovados (eram 568), com as 71 batalhas de rota vencidas. Depois do primeiro teste, as portas do Centro e do Mart de Verdanturf ganharam a tabela de animação do par General + Mauville. O warp já funcionava sem ela; o instalador agora registra uma tabela por secundário de cidade.

## Treinadores além do limite, sem quebrar saves

As vagas reaproveitadas estavam acabando (restavam 16). Aumentar `MAX_TRAINERS_COUNT` mudaria a
posição de todas as flags de sistema e o tamanho do save. A solução adotada não mexe em nenhum dos
dois:

- **Bloco extra de flags:** IDs de treinador a partir de 768 guardam a flag de "vencido" no bloco de
  event flags 0x300–0x3D7. São 216 flags que nenhum script, mapa ou código usa, conferido por busca
  em `data/` e `src/`. Ninguém chega a essa faixa por aritmética: as flags de história ficam abaixo e
  os itens escondidos começam em 0x3E8.
- **`GetTrainerFlagId(trainerId)`** (`src/battle_setup.c`, declarado em `battle_setup.h`): é o único
  lugar que calcula a flag. As cinco contas `TRAINER_FLAGS_START + id` passaram a usá-lo.
- **Limite verificado na compilação:** um `STATIC_ASSERT` garante que
  `NUM_TRAINERS <= MAX_TRAINERS_COUNT + EXTRA_TRAINER_FLAGS_COUNT`.
- **Capacidade:** cabem até 984 treinadores. Os treinadores novos voltam a receber IDs próprios
  (`"new"`), e as vagas reaproveitadas ficam para os ginásios de Hoenn.
- **Teste da ROM:** o harness usa a mesma função.

## Johto, lote 9: Routes 38 e 39 e Olivine City

**Mapas novos:** o portão oeste de Ecruteak, as Routes 38 e 39 (secundário `Route38_Farmland`) e
Olivine City (secundário `OlivineCity`). Em Ecruteak, o warp do portão entrou primeiro, e as portas
do Centro e do Mart foram renumeradas junto com os interiores. A regra nova é `MB_LONG_GRASS` (e a
borda sul), que vira grama alta, porque o FireRed não tem grama longa.

- **Olivine:** Centro Pokémon e Mart do FireRed, com a lista do HGSS. A heal location fica em
  (15,44), a flag é `FLAG_WORLD_MAP_OLIVINE_CITY` (0x8CE), e a cidade é destino de Fly. A porta
  deslizante foi registrada para o par General + Olivine.
- **Treinadores (11, IDs 767–777):** Harry, Dana, Olivia, Toby, Chad e Valerie (Route 38), e Norman,
  Ruth, Derek, Eugene e Jamie (Route 39). Do Dana em diante, todos usam o bloco extra de flags. A
  Jamie só aparece à noite no HNS; aqui fica sempre.
- **Eventos:**
  - Lax Incense, TM31 Brick Break e Nugget (no lugar da Big Nugget). A bola da TM34 ficou de fora: no HNS ela está em x=53 de um mapa com 52 de largura;
  - o policial do portão, a moça da Route 39 e os marinheiros de Olivine;
  - as placas;
  - 47 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama nas Routes 38 e 39.

**Fica para depois:**

- a fazenda (Moomoo Milk);
- o Ginásio da Jasmine, o Farol, o café e o porto;
- o Silver, a sombra da Route 39 e o atendente do Eon Ticket;
- a Route 40.

**Resultado:** 673 casos aprovados (eram 626), com as 82 batalhas de rota vencidas. Isso inclui os treinadores com IDs de 768 a 777, cuja flag de "vencido", conferida depois de cada vitória, fica no bloco extra.

## Hoenn, lote 4: Route 117 e Mauville City

**Mapas novos:** a Route 117 e Mauville City, ambas com o secundário `hoenn_pilot_mauville`.
Verdanturf ganhou a conexão leste. O tileset foi reconvertido para os três mapas que o usam: ficou
com 217 tiles e 150 metatiles. Com isso, a ordem dos metatiles mudou, e Verdanturf foi reinstalada
com a ordem nova. Os atributos do lote 3 e do lote 4 foram regenerados juntos.

- **Mauville:** Centro Pokémon e Mart do FireRed. A flag é `FLAG_WORLD_MAP_MAUVILLE_CITY` (0x8CF),
  e a cidade é destino de Fly.
- **Treinadores (9, IDs 778–786, todos no bloco extra de flags):** Dylan, Lydia, Isaac, Maria,
  Derek, Anna & Meg (batalha dupla), Brandi, Aisha e Melina. Os triatletas usam o sprite de
  Cooltrainer, porque o FireRed não tem o corredor.
- **Eventos:**
  - Great Ball e Revive (Route 117) e X Speed (Mauville), com as flags 0x0E2–0x0E4;
  - a árvore de Cut da Route 117;
  - a moça das flores, o menino e a menina da creche na Route 117, e cinco moradores de Mauville. O
    menino da TV fica sem o ramo da flag `FLAG_TV_EXPLAINED`;
  - as placas;
  - 47 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca da Route 117, iguais às tabelas do Emerald.

**Fica para depois:**

- a Creche (o casal e os Pokémon do quintal);
- o Wally, o tio dele, o Wattson, o Scott e o tutor de Rollout;
- o Ginásio, a loja de bicicletas, o Game Corner e as casas de Mauville;
- as árvores de berry e o item escondido;
- a Route 110 ao sul e a Route 111 ao norte.

**Resultado:** 721 casos aprovados (eram 673), com as 91 batalhas de rota vencidas, incluindo a dupla Anna & Meg. As caminhadas novas cruzam Verdanturf → Route 117 → Mauville e entram e saem do Centro e do Mart.

## Johto, lote 10: Route 42 e Mahogany Town

**Mapas novos:** o portão leste de Ecruteak, a Route 42 e Mahogany Town. São os primeiros mapas com
o primário Johto NorthEast, que no HNS usa a mesma animação do Johto General. O secundário é o de
Mahogany. Ecruteak ganhou a conexão leste e o warp do portão.

- **Travessia:** a Route 42 do HNS só atravessa com Surf, como no jogo original. A parte oeste vai
  do portão até a entrada do Mt. Mortar, e a parte leste chega a Mahogany. O Mt. Mortar fica fechado
  por enquanto, então seus três warps saíram.
- **Ajustes no instalador:**
  - o HNS chama a cidade de `MAP_MAHOGANYTOWN`, sem separar as palavras. A tabela `MAP_ID_FIX` usa
    `MAP_JOHTO_MAHOGANY_TOWN`, o nome que os interiores esperam;
  - regra nova: `MB_SEAWEED_NO_SURFACING`, que aparece num único tile do telhado do Centro Pokémon
    (célula bloqueada). Aqui ele vira normal.
- **Mahogany:** Centro Pokémon do FireRed, e a porta da loja de lembranças leva ao Mart do FireRed,
  com a lista do HGSS de depois do esconderijo da Rocket. A heal location fica em (21,20), a flag é
  `FLAG_WORLD_MAP_MAHOGANY_TOWN` (0x8D0), e a cidade é destino de Fly. A porta da loja (0x2A2) usa a
  imagem e a paleta da porta de Azalea, como no HNS, que procura portas só pelo metatile.
- **Treinadores (3, IDs 787–789):** Tully, Benjamin e Shane.
- **Eventos:**
  - Super Potion e Ultra Ball, com as flags 0x0E5 e 0x0E6. A Modest Mint ficou de fora, porque o
    FireRed não tem item de natureza;
  - a árvore de Cut;
  - o policial do portão e três moradores de Mahogany. O avô fica sem o ramo de depois do
    esconderijo;
  - as placas;
  - 18 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca da Route 42 (tabelas do dia).

**Fica para depois:**

- o Mt. Mortar;
- o Suicune e o Eusine;
- o vendedor de Rage Candy Bar, a casa e o Ginásio do Pryce;
- as Routes 43 e 44 e o Lake of Rage.

**Resultado:** 748 casos aprovados (eram 721), com as 94 batalhas de rota vencidas. As caminhadas novas passam pelo portão leste de Ecruteak, cruzam a borda Route 42 → Mahogany e entram e saem do Centro e do Mart.

## Hoenn, lote 5: Route 110 e Slateport City

**Mapas novos:** a Route 110, ao sul de Mauville, e Slateport City. A Route 110 também se liga à
borda leste da Route 103.

- **Tilesets:**
  - o secundário de Mauville foi reconvertido para os quatro mapas que o usam: ficou com 295 tiles e
    304 metatiles. Verdanturf, a Route 117 e Mauville foram reinstaladas com a ordem nova, e os
    atributos dos lotes 3, 4 e 5 foram regenerados juntos;
  - Slateport ganhou o secundário `hoenn_pilot_slateport` (325 tiles e 270 metatiles, limitado à
    cidade), com as paletas 13–15 iguais às dos outros secundários de Hoenn.
- **Regras novas:** `MB_BRIDGE_OVER_OCEAN` e `MB_BIKE_BRIDGE_OVER_BARRIER` (o tabuleiro da Cycling
  Road) e `MB_VASE` (decoração de Slateport). O FireRed não tem esses comportamentos, então eles
  viram terreno normal. A elevação e a colisão do mapa continuam valendo.
- **Cycling Road:** a pista elevada só se alcança pelos portões, que ficam fechados neste lote. Os
  sete ciclistas e triatletas da pista ficaram de fora. A busca por elevação confirmou que a
  estrada de baixo liga Mauville a Slateport a pé.
- **Slateport:** Centro Pokémon e Mart do FireRed, com a lista do Emerald. A flag é
  `FLAG_WORLD_MAP_SLATEPORT_CITY` (0x8D1), e a cidade é destino de Fly.
- **Treinadores (9, IDs 790–798):** Edward, Jaclyn, Edwin, Dale, Timmy, Isabel, Kaleb, Alyssa e
  Joseph. A busca não alcança a Jaclyn nem a Rare Candy a pé pela estrada de baixo.
- **Eventos:**
  - Dire Hit, Rare Candy e Elixir, com as flags 0x0E7–0x0E9;
  - quatro pedestres na Route 110 e 14 moradores de Slateport. Os ramos da entrevista do Stern, do
    Secret Power e da Equipe Aqua ficaram de fora (vale o texto do fim da história);
  - as placas;
  - 60 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca da Route 110, e água e pesca de Slateport, iguais às
  tabelas do Emerald.

**Fica para depois:**

- a Cycling Road e seus portões, a New Mauville e a Trick House;
- o Museu Oceânico, o estaleiro do Stern, o porto, o mercado, a Battle Tent, o Fã-Clube e a casa
  do Avaliador de Nomes;
- a Equipe Aqua, o rival, o Birch, a Gabby e o Ty, o Scott e os vendedores;
- as Routes 109 e 134 e a praia ao sul.

**Resultado:** 813 casos aprovados (eram 748), com as 103 batalhas de rota vencidas. As caminhadas novas cruzam Mauville → Route 110 → Slateport e entram e saem do Centro e do Mart.

## Johto, lote 11: Route 43 e Lake of Rage

**Mapas novos:** o portão norte de Mahogany, a Route 43, o portão do pedágio no meio dela e o Lake
of Rage. Todos usam o par Johto NorthEast + Mahogany (os portões, Johto Building + Gate Standard).
Mahogany ganhou a conexão norte e o warp do portão. O Centro e o Mart foram renumerados junto.

- **Portão do pedágio:** os Rockets ficaram de fora, e o policial está no posto, como depois do
  esconderijo de Mahogany. Ele dá a TM36 Sludge Bomb uma vez (flag 0x0EA).
- **Treinadores (10, IDs 799–808):** Spencer, Tiffany, Ben, Marvin, Ron e Brent (Route 43), e Andre,
  Raymond, Lois e Aaron (Lake of Rage).
- **Eventos:**
  - Max Ether (Route 43), e Full Restore, Max Revive e Red Flute (Lake of Rage), com as flags
    0x0EB–0x0EE;
  - os policiais dos dois portões e três pessoas no lago. O policial de Mahogany e o avô do lago
    usam o texto de depois do esconderijo;
  - as placas;
  - 40 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca da Route 43, e pesca no Lake of Rage (a água do lago
  tem 12 vagas no HNS e ficou de fora, como em Ecruteak).

**Fica para depois:**

- o Gyarados vermelho, o Lance, o Pryce e o Wesley;
- as duas casas do lago, entre elas a do Mestre da Pesca;
- a Route 44 e o Ice Path.

**Resultado:** 851 casos aprovados (eram 813), com as 113 batalhas de rota vencidas. As caminhadas novas passam pelos dois portões e cruzam a borda Route 43 → Lake of Rage.

## Hoenn, lote 6: Routes 118 e 111

**Mapas novos:** a Route 118, a leste de Mauville, e a Route 111, ao norte (até o deserto e as
bordas das Routes 112 e 113, que ainda não existem).

- **Segundo secundário de Mauville:** o primeiro já não comportava mais mapas (com as duas rotas,
  seriam 458 tiles para 384 vagas). As Routes 118 e 111 usam uma segunda cópia,
  `hoenn_pilot_mauville_east` (202 tiles e 132 metatiles), com ordem própria em
  `hoenn-tilesets-mauville_east.json`.
- **Regras novas:**
  - `MB_DEEP_SAND` vira `MB_SAND`, que deixa as mesmas pegadas, porque o FireRed não tem areia
    funda;
  - `MB_MUDDY_SLOPE` (quatro tiles da Route 111) vira normal, porque o FireRed não tem Mach Bike.
- **Caminho:** as duas pedras de Rock Smash da Route 111 ficaram de fora. A passagem para o norte
  fica aberta, como no Rusturf Tunnel.
- **Treinadores (24, IDs 809–832):**
  - Route 118: Perry, Rose, Wade, Chester, Barny, Dalton e Deandre;
  - Route 111: Heidi, Drew, Dusty, Beau, Becky, Irene, Travis, Daisuke, Brooke, Wilton, Tyron,
    Celina, Bianca, Hayden, Bryan, Celia e Branden.

  As classes que o FireRed tem em duas versões usam a versão de Ruby/Sapphire (`RS_`).
- **Eventos:**
  - Hyper Potion (Route 118), e TM37 Sandstorm, Stardust, HP Up e Elixir (Route 111), com as flags
    0x0EF–0x0F3;
  - uma árvore de Cut em cada rota;
  - a menina do Surf, os dois homens da Route 111 e o montanhista da Mirage Tower (sem os ramos da
    torre);
  - as placas;
  - 85 textos traduzidos para PT-BR. O "Groan…" do Hayden reaproveita a tradução que já existia.
- **Pokémon selvagens:** grama, água e pesca das duas rotas, iguais às tabelas do Emerald. O Rock
  Smash da Route 111 ficou de fora.

- **Mapas com mais de 127 tiles:** a Route 111 tem 140 de altura. As funções de warp do FireRed
  (`SetWarpDestination`, `SetWarpData`, `SetDynamicWarpWithCoords`, `SetEscapeWarp`,
  `SetFixedDiveWarp`, `SetFixedHoleWarp` e `SetContinueGameWarp`) recebiam x e y como `s8`, então
  y=131 virava -125. O teste de conversa mostrou o erro: o jogador caía no meio do mapa. Os
  parâmetros passaram a ser `s16`, o mesmo tipo de `struct WarpData`. Os valores "sem coordenada"
  dos scripts são `.2byte -1`, que continuam valendo -1.

- **Teste com treinadores que andam:** o Daisuke anda para os lados. Na batalha de teste, ele
  saía da frente do jogador antes do A. O harness já congelava os NPCs nos casos de conversa até o
  A. Agora também congela nas batalhas de rota.

**Fica para depois:**

- a Gabby e o Ty, o Steven, o pescador da Good Rod, a menina das berries e os Winstrate;
- a Terra Cave, a Mirage Tower, as Desert Ruins, a parada de descanso e o Trainer Hill;
- a tempestade de areia e os GO-GOGGLES;
- as Routes 112, 113, 119 e 123.

**Resultado:** 921 casos aprovados (eram 851), com as 137 batalhas de rota vencidas. As caminhadas novas cruzam Mauville → Route 118 e Mauville → Route 111.

## Johto, lote 12: Routes 44 e 46

**Mapas novos:**

- a Route 44, a leste de Mahogany. É o primeiro mapa com o secundário de Cianwood (Johto
  NorthEast + `CianwoodCity`). A entrada do Ice Path fica fechada;
- a Route 46, ao norte do portão da Route 29. O portão já existia e agora ganhou o warp norte.

O HNS também liga a Route 46 à borda norte da Route 29, e a conexão foi instalada. Essa borda não
tem célula livre nos dois lados, então o caminho a pé é o portão. O teste que exigia só duas
conexões na Route 29 passou a aceitar a terceira.

- **Regra nova:** `MB_BRIDGE_OVER_OCEAN` (a ponte da Route 44). No Johto ela vira normal, como no
  lote 5 de Hoenn: a elevação e a colisão continuam valendo.
- **Treinadores (10, IDs 833–842):** Phil, Edgar, Wilton, Zach, Allen, Cybil e Vance (Route 44), e
  Ted, Erin e Bailey (Route 46). Os times do HNS aqui já são de níveis 35–40. Com o +60 de sempre,
  todos chegariam a 100, e o Zach venceu a batalha de teste. Por isso estes dez usam +50 (níveis
  85–90), logo acima dos treinadores da Route 43 (84–88).
- **Time do teste de batalha:** mesmo com +50, o Heracross do Zach derrubava o Snorlax com dois
  Close Combat. O teste agora monta seis Pokémon: o 1º, 2º, 4º e 6º são Snorlax (as batalhas
  duplas usam os dois primeiros), e o 3º e o 5º são um Gengar treinado com Night Shade. O Gengar
  é imune a golpes Fighting e Normal. Times com algum Pokémon do tipo Normal, que o Night Shade não
  atinge, ficam só com Snorlax: o Pidgeot do Vance prendia o Gengar até o tempo da cena acabar.
  Os dois ficam com um golpe só. O Murkrow do Vance usa Torment, e o teste, que sempre escolhe o
  primeiro golpe, repetia o golpe bloqueado sem parar. Com um golpe só, o jogo usa Struggle no turno
  bloqueado.
- **Eventos:**
  - Elixir, Max Repel e Ultra Ball (Route 44) e Revive (Route 46), com as flags 0x0F4–0x0F7;
  - as placas;
  - 33 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca da Route 44, e grama da Route 46 (tabelas do dia; Rock
  Smash fora).

**Fica para depois:**

- o Ice Path e Blackthorn City;
- a Dark Cave e a Route 45;
- os Pokémon decorativos e as árvores de berry.

**Resultado:** 950 casos aprovados (eram 921), com as 147 batalhas de rota vencidas, todas com o time de teste novo. As caminhadas novas cruzam Mahogany → Route 44 e passam pelo portão da Route 29 para a Route 46.

## Hoenn, lote 7: Route 109

**Mapa novo:** a Route 109, a praia ao sul de Slateport. A Casa de Praia fica fechada.

- **Tileset:** o secundário de Slateport foi reconvertido para Slateport e a Route 109 (375 tiles e
  301 metatiles). Slateport foi reinstalada com a ordem nova, e os atributos dos lotes 5 e 7 foram
  regenerados juntos.
- **Treinadores (13, IDs 843–855):** David e Alice (nadadores), Huey, Edmond, Ricky, Lola, Gwen,
  Austina, Carter, Mel & Paul (batalha dupla), Hailey, Chandler e Elijah. Os nadadores ficam na
  água: o teste não fala com eles nem batalha, como nos outros lotes. O David fica longe da areia,
  sem célula livre ao lado, e o teste agora pula esse caso de nadador em vez de falhar.
- **Movimento:** os meninos de boia usam `MOVEMENT_TYPE_WALK_SLOWLY_IN_PLACE_*`, que o FireRed não
  tem. O instalador de eventos agora troca esse movimento pelo `WALK_IN_PLACE` equivalente. O ROM
  não linkava sem isso.
- **Sprites:** os meninos de boia usam o sprite de terra do FireRed (`TUBER_M_LAND`), e o velho do
  Zigzagoon usa `OLD_MAN_1`.
- **Eventos:**
  - PP Up e Potion, com as flags 0x0F8 e 0x0F9;
  - a menina da Soft Sand dá o item uma vez (flag 0x0FA);
  - a menina da Casa de Praia, o menino do castelo de areia, a mãe e o velho do Zigzagoon;
  - as placas;
  - 52 textos traduzidos para PT-BR. O "Groan…" do Ricky reaproveita a tradução que já existia.
- **Pokémon selvagens:** água e pesca, iguais às tabelas do Emerald.

**Fica para depois:**

- o Sr. Briney e o barco para Dewford;
- a Casa de Praia;
- o Zigzagoon e os itens escondidos;
- a Route 108 e o mar a oeste.

**Resultado:** 983 casos aprovados (eram 950), com as 158 batalhas de rota vencidas, incluindo a dupla Mel & Paul. A caminhada nova cruza Slateport → Route 109.

## Johto, lote 13: Route 45 e Blackthorn City

**Mapas novos:** Blackthorn City (Johto NorthEast + secundário `Blackthorn`) e a Route 45, que desce
dela até a Route 46. As bordas Blackthorn ↔ Route 45 e Route 45 ↔ Route 46 se cruzam a pé nos dois
sentidos.

- **Blackthorn:**
  - Centro Pokémon e Mart do FireRed, com a lista do HGSS;
  - a heal location fica em (27,49), a flag é `FLAG_WORLD_MAP_BLACKTHORN_CITY` (0x8D2), e a
    cidade é destino de Fly;
  - a porta deslizante foi registrada para o par NorthEast + Blackthorn;
  - a conexão oeste com a Route 44 entrou, mas a borda é toda bloqueada (o caminho do HNS é o Ice
    Path, ainda fechado).
- **Treinadores (8, IDs 856–863):** Erik, Ryan, Michael, Kelly, Kenji, Timothy, Parry e Quentin.
  Usam +50, como na Route 44.
- **Eventos:**
  - Full Heal, Nugget, Elixir e Max Potion, com as flags 0x0FB–0x0FE;
  - quatro moradores de Blackthorn. O menino do Ginásio, o ancião do Dragon's Den e o Santos têm
    ramos de história e ficaram de fora;
  - as placas;
  - 33 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama e pesca na Route 45, e pesca em Blackthorn. A água tem 12 vagas no
  HNS e ficou de fora. A tabela de grama de Blackthorn no HNS é toda `SPECIES_NONE` e também ficou
  de fora.

**Fica para depois:**

- o Ice Path, o Dragon's Den e a Dark Cave;
- o Ginásio da Clair e as casas;
- o Santos.

**Resultado:** 1018 casos aprovados (eram 983), com as 166 batalhas de rota vencidas. As caminhadas novas cruzam Blackthorn → Route 45 → Route 46 e entram e saem do Centro e do Mart de Blackthorn.

## Hoenn, lote 8: Route 112 e Lavaridge Town

**Mapas novos:** a Route 112, a oeste da Route 111, e Lavaridge Town, que se liga à borda oeste
dela.

- **Tileset:** novo secundário `hoenn_pilot_lavaridge` (213 tiles e 120 metatiles, limitado aos dois
  mapas), com as paletas 13–15 iguais às dos outros secundários de Hoenn.
- **Regras novas:**
  - `MB_HOT_SPRINGS` tem o mesmo nome no FireRed (as fontes termais de Lavaridge);
  - `MB_NO_RUNNING` (dois tiles) vira normal.
- **Lavaridge:** Centro Pokémon e Mart do FireRed, com a lista do Emerald. A flag é
  `FLAG_WORLD_MAP_LAVARIDGE_TOWN` (0x8D3), e a cidade é destino de Fly. A porta dos fundos do Centro
  (a das fontes termais) fica fechada.
- **Treinadores (6, IDs 864–869):** Brice, Larry, Carol, Trent, Bryant e Shayla.
- **Sprite:** as velhinhas das fontes termais usam `OLD_WOMAN`.
- **Eventos:**
  - Nugget (flag 0x0FF);
  - o montanhista da Route 112 e seis moradores de Lavaridge;
  - as placas;
  - 31 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama da Route 112, igual à tabela do Emerald.

**Fica para depois:**

- o teleférico, o Mt. Chimney, o Fiery Path e o Jagged Pass;
- o Ginásio da Flannery, a loja de ervas e a casa;
- os Magma, o rival e a mulher do Ovo;
- as árvores de berry e o item escondido.

**Resultado:** 1054 casos aprovados (eram 1018), com as 172 batalhas de rota vencidas. As caminhadas novas cruzam Route 111 → Route 112 e Lavaridge → Route 112, e entram e saem do Centro e do Mart de Lavaridge.

## Johto, lote 14: Routes 40 e 41 e Cianwood City

**Mapas novos:** a Route 40 (praia a oeste de Olivine, Johto General + secundário de Olivine), a
Route 41 (o mar das Whirl Islands) e Cianwood City (Johto NorthEast + secundário de Cianwood).
Olivine ganhou a conexão oeste. O resto do caminho até Cianwood é pelo mar, com Surf.

- **Regras novas:**
  - `MB_DEEP_WATER` tem o mesmo nome no FireRed: é água de Surf, com encontros;
  - `MB_WATER_SOUTH_ARROW_WARP` e `MB_WATER_NORTH_ARROW_WARP` (a passagem entre as Routes 40 e 41)
    viram água do mar, porque o FireRed não tem seta de warp na água. As duas rotas também se ligam
    por conexão de mapa;
  - `MB_CABLE_BOX_RESULTS_1` (um tile de Cianwood) vira normal.
- **Instalador mais seguro:**
  - a falta de regra apareceu no meio da instalação, quando as pastas dos tilesets do Johto já
    tinham sido apagadas. Agora o instalador confere todas as regras antes de mexer em qualquer
    pasta;
  - a música `MUS_HG_CIANWOOD` não existe no FireRed, e o ROM não linkava. Ela virou `MUS_CINNABAR`,
    e o instalador agora recusa música do HNS sem mapeamento.
- **Cianwood:**
  - Centro Pokémon do FireRed;
  - a porta da farmácia leva ao Mart do FireRed, com a lista da farmácia do HGSS. A porta usa a
    imagem `cianwood.png` com a paleta 11, como no HNS;
  - a heal location fica em (31,46), a flag é `FLAG_WORLD_MAP_CIANWOOD_CITY` (0x8D4), e a cidade é
    destino de Fly.
- **Treinadores (14, IDs 870–883):** todos nadadores. Elaine, Simon, Paula e Randall (Route 40), e
  Berke, Charlie, Denise, Kara, Kaylee, George, Kirk, Susie, Mathew e Wendy (Route 41). Como nos
  outros lotes, o teste não batalha com nadadores, porque estão na água.
- **Sprites:** os nadadores usam os sprites de água do FireRed (`SWIMMER_*_WATER`), e o engenheiro
  usa `WORKER_M`.
- **Eventos:**
  - dois moradores da Route 40;
  - quatro moradores de Cianwood e as placas;
  - 52 textos traduzidos para PT-BR.
- **Pokémon selvagens:** água e pesca nas Routes 40 e 41, e pesca em Cianwood (a água da cidade tem
  12 vagas no HNS).

**Fica para depois:**

- as Whirl Islands e os redemoinhos;
- as pedras de Rock Smash;
- o Ginásio do Chuck, a mulher dele (Fly) e as casas;
- o Eusine e a Monica;
- a Cliff Edge Cave e o portão do Trainer Hill.

**Resultado:** 1070 casos aprovados (eram 1054). As 172 batalhas de rota continuam vencidas; os 14 nadadores novos não entram nessa conta. As caminhadas novas cruzam Olivine → Route 40 e Cianwood → Route 41, e entram e saem do Centro e da farmácia de Cianwood.

## Hoenn, lote 9: Route 113 e Fallarbor Town

**Mapas novos:** a Route 113, a oeste da Route 111, e Fallarbor Town. A Route 113 também se liga à
borda norte da Route 112.

- **Tileset:** novo secundário `hoenn_pilot_fallarbor` (248 tiles, limitados aos dois mapas). Os
  metatiles cabem sem compactar, então os mapas foram preparados com `prepare_region_pilot.py`.
  As paletas 13–15 são iguais às dos outros secundários de Hoenn.
- **Regra nova:** `MB_ASHGRASS` vira grama alta com encontros. O FireRed não tem cinza nem a coleta
  de fuligem.
- **Fallarbor:** Centro Pokémon e Mart do FireRed, com a lista do Emerald. A flag é
  `FLAG_WORLD_MAP_FALLARBOR_TOWN` (0x8D5), e a cidade é destino de Fly.
- **Treinadores (10, IDs 884–893):** Jaylen, Dillon, Madeline, Lao, Lung, Tori & Tia (batalha
  dupla), Wyatt, Lawrence, Sophie e Coby.
- **Eventos:**
  - Max Ether, Super Repel e Hyper Potion, com as flags 0x100–0x102;
  - dois moradores da Route 113 e três de Fallarbor. O velho de Fallarbor usa o texto de depois do
    Mt. Chimney;
  - as placas;
  - 47 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama (cinza) da Route 113, igual à tabela do Emerald.

**Fica para depois:**

- a oficina de vidro e a White Flute;
- a Terra Cave;
- a Battle Tent, a casa do Prof. Cozmo e o Move Relearner;
- o Azurill;
- a Route 114 e as Meteor Falls.

**Resultado:** 1116 casos aprovados (eram 1070), com as 182 batalhas de rota vencidas, incluindo a dupla Tori & Tia. As caminhadas novas cruzam Route 111 → Route 113 e Fallarbor → Route 113, e entram e saem do Centro e do Mart de Fallarbor.

## Johto, lote 15: Routes 27 e 26

**Mapas novos:** a Route 27, a leste de New Bark (Johto General + secundário de New Bark), e a parte
sul da Route 26 (Johto General + secundário de Blackthorn), que sobe em direção à Victory Road. New
Bark ganhou a conexão leste, mas essa borda é só água: o caminho para a Route 27 é com Surf.

- **Regras e instalador:**
  - `MB_BRIDGE_OVER_POND_MED` (a ponte da Route 27) vira normal, como as outras pontes;
  - a checagem nova do instalador encontrou essa falta antes de mexer em qualquer pasta;
  - a música `MUS_HG_ROUTE26` vira `MUS_ROUTE24`.
- **Treinadores (9, IDs 894–902):** Megan, Brian, Jose, Blake, Gilbert, Reena e Scott (Route 27), e
  Richard e Gaven (Route 26). Os times do HNS aqui já são de nível 42–50. Com +45, eles ficam entre
  87 e 95, sem chegar a 100.
- **Eventos:**
  - Rare Candy, Moon Stone, TM22 Solar Beam e Revive, com as flags 0x103–0x106;
  - o homem que avisa que você entrou em Kanto;
  - as placas das Tohjo Falls;
  - 29 textos traduzidos para PT-BR.
- **Testes:** a checagem de que New Bark só tinha uma conexão passou a aceitar a segunda, com a
  Route 27.
- **Pokémon selvagens:** grama, água e pesca nas duas rotas (tabelas do dia; Rock Smash fora).

**Fica para depois:**

- as Tohjo Falls e a casa da Route 27;
- a metade norte da Route 26, com o Jake e a Joyce, o portão e as casas;
- a Victory Road.

**Resultado:** 1142 casos aprovados (eram 1116), com as 191 batalhas de rota vencidas. A caminhada nova cruza Route 27 → Route 26. Essa rodada do teste levou cerca de 30 minutos, contra uns 10 das anteriores.

## Hoenn, lote 10: Routes 114 e 115

**Mapas novos:** a Route 114, a oeste de Fallarbor, e a Route 115, ao norte de Rustboro. Rustboro
ganhou a conexão norte, e Fallarbor a oeste.

- **Tileset:** as duas rotas usam o secundário de Fallarbor. Convertido para os quatro mapas, ele
  sai idêntico (os mesmos 248 tiles), então não foi preciso reconverter. Os mapas foram preparados
  com `prepare_region_pilot.py`.
- **Regra nova:** `MB_WATERFALL` tem o mesmo nome no FireRed (a cachoeira da Route 114).
- **Caminho:** as pedras de Rock Smash ficaram de fora, então os caminhos ficam abertos.
- **Treinadores (22, IDs 903–924):**
  - Route 114: Lenny, Lucas, Shane, Nancy, Steve, Nolan, Claude, Bernie, Tyra & Ivy (batalha
    dupla), Charlotte, Angelina e Kai;
  - Route 115: Timothy, Nob, Cyndy, Koichi, Hector, Kyra, Jaiden, Helene, Alix e Marlene.
- **Eventos:**
  - nove itens (Rare Candy, Protein, Energy Powder, Super Potion, TM01 Focus Punch, Iron, Great
    Ball, PP Up e Heal Powder), com as flags 0x107–0x10F;
  - o senhor do Roar dá a TM05 uma vez (flag 0x110);
  - a moça da Route 115;
  - as placas;
  - 79 textos traduzidos para PT-BR.
- **Elevação:** no Emerald, a moça da Route 115 tem elevação 3 e está num planalto de elevação 5.
  Ela só passa para 5 depois do primeiro passo, e até lá não dá para falar com ela (no teste, que
  congela os NPCs, nunca). O instalador ganhou a tabela `ELEVATIONS`, que a põe direto em 5.
- **Pokémon selvagens:** grama, água e pesca nas duas rotas, iguais às tabelas do Emerald (o Rock
  Smash da Route 114 ficou de fora).

**Fica para depois:**

- as Meteor Falls e a Terra Cave;
- as casas do Maníaco por Fósseis e da Lanette;
- o Poochyena, o homem do Berry Crush, as árvores de berry, as bases secretas e os itens escondidos.

**Resultado:** 1205 casos aprovados (eram 1142), com as 213 batalhas de rota vencidas, incluindo a dupla Tyra & Ivy. As caminhadas novas cruzam Fallarbor → Route 114 e Rustboro → Route 115.

## Johto, lote 16: Dark Cave

**Mapas novos:** os dois lados da Dark Cave (Johto General + secundário de caverna, que já existia
desde a Union Cave). Com eles voltam três entradas que estavam fechadas: Route 31 → lado sul,
Route 46 → lado sul e Route 45 → lado norte. Os dois lados também se ligam por dentro.

- **Escuridão:** como no HNS, a caverna exige Flash (`requires_flash`).
- **Música:** `MUS_HG_ICE_PATH` vira `MUS_MT_MOON`. A checagem do instalador avisa quando falta essa
  troca.
- **Caminho:** as pedras de Rock Smash ficaram de fora, então os caminhos ficam abertos.
- **Eventos:**
  - Potion, Revive, Max Revive, Elixir, Black Flute e Star Piece, com as flags 0x111–0x116;
  - o rapaz dos Black Glasses dá o item uma vez (flag 0x117);
  - 2 textos traduzidos para PT-BR.
- **Pokémon selvagens:** chão, água e pesca dos dois lados (no lado norte, a tabela do dia).

**Fica para depois:** nada no mapa da caverna; as pedras de Rock Smash continuam fora, como nas
rotas.

**Resultado:** 1216 casos aprovados (eram 1205), com as 213 batalhas de rota vencidas. As caminhadas novas entram na caverna pelas Routes 31, 46 e 45 e passam do lado sul para o norte.

## Hoenn, lote 11: Route 119 e Fortree City

**Mapas novos:** a Route 119, ao norte da Route 118, e Fortree City.

- **Tileset:** novo secundário `hoenn_pilot_fortree` (181 tiles, limitados aos dois mapas). Os
  metatiles cabem sem compactar, e os mapas foram preparados com `prepare_region_pilot.py`.
- **Regras novas:**
  - `MB_LONG_GRASS` e `MB_LONG_GRASS_SOUTH_EDGE` viram grama alta com encontros, como no Johto;
  - `MB_FORTREE_BRIDGE` (as passarelas de Fortree) vira normal. A elevação e a colisão continuam
    valendo;
  - os trilhos da Acro Bike (`MB_*_RAIL`) viram normais. O FireRed não tem Acro Bike, então dá
    para andar por eles.
- **Fortree:** Centro Pokémon e Mart do FireRed, com a lista do Emerald. A flag é
  `FLAG_WORLD_MAP_FORTREE_CITY` (0x8D6), e a cidade é destino de Fly. O Kecleon que bloqueia o
  Ginásio ficou de fora; o Ginásio continua fechado.
- **Treinadores (17, IDs 925–941):** Greg, Taylor, Donald, Jackson, Brent, Catherine, Doug, Kent,
  Yasu, Takashi, Hugh, Phil, Hideo, Chris, Rachel, Dayton e Fabian.
- **Sprites:** o menino do Game Boy usa `GBA_KID`, e o ciclista usa `COOLTRAINER_M`.
- **Eventos:**
  - nove itens, com as flags 0x118–0x120;
  - três pessoas na Route 119 e seis moradores de Fortree. A moça do Ginásio usa o texto de depois
    que o Kecleon sai;
  - as placas;
  - 65 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca da Route 119, iguais às tabelas do Emerald.
- **Limite de treinadores:** com este lote são 942 IDs. O bloco extra de flags comporta até 984,
  então sobram 42 vagas. Antes de passar disso, vai ser preciso ampliar o bloco.

**Fica para depois:**

- a Equipe Aqua, o rival e o Scott;
- o Instituto do Clima e a casa da Route 119;
- o Kecleon, o Ginásio da Winona, as casas e a loja de decoração;
- as árvores de berry, as bases secretas e os itens escondidos.

**Resultado:** 1283 casos aprovados (eram 1216), com as 230 batalhas de rota vencidas. As caminhadas novas cruzam Route 118 → Route 119 → Fortree e entram e saem do Centro e do Mart de Fortree.

## Treinadores: segundo bloco extra de flags

Com o lote 11 de Hoenn, os IDs chegaram a 942, perto do limite de 984 do primeiro bloco extra.
Agora existe um segundo bloco, com as 67 flags sem nome de 0x4BD a 0x4FF. Elas ficam logo antes de
`TRAINER_FLAGS_START`, e nada em `data/` ou `src/` as usa (conferido por busca).

- `GetTrainerFlagId` passa para o segundo bloco quando o primeiro acaba.
- O `STATIC_ASSERT` agora soma os dois blocos, e o limite passa a ser 1051 treinadores.
- Os saves continuam compatíveis: as flags de treinador e de sistema não mudaram de lugar.
- Nenhum treinador usa o segundo bloco ainda (o primeiro vai até o ID 983). As batalhas de teste vão
  conferir a flag de vitória nesse bloco quando os IDs passarem de 983.

## Johto, lote 17: Ice Path 1F e Mt. Mortar 1F

**Mapas novos:**

- o 1F do Ice Path (Johto General + secundário `Cave_Ice`), que liga a Route 44 a Blackthorn;
- as duas metades do 1F do Mt. Mortar (secundário `Cave_Gray`), com as três entradas da Route 42.

Os andares de baixo do Ice Path e o 2F e o B1F do Mt. Mortar continuam fechados. Blackthorn ganhou
o warp do Ice Path, e o Centro e o Mart foram renumerados junto.

- **Regras novas:**
  - `MB_ICE` tem o mesmo nome no FireRed, com o deslize das Seafoam. Ganhou encontros como o chão
    de caverna;
  - `MB_MOUNTAIN_TOP` tem o mesmo nome;
  - `MB_NORTHWARD_CURRENT` é a correnteza do FireRed, na água;
  - `MB_WATERFALL` tem o mesmo nome.
- **Treinadores (2, IDs 942–943):** Markus e Miller, no Mt. Mortar. Eles ainda cabem no primeiro
  bloco, que vai até o ID 983; o segundo começa no 984.
- **Eventos:**
  - 12 itens, entre eles a HM07 Waterfall e a King's Rock, com as flags 0x121–0x12C. O script
    "Full Incense" do HNS dá um Revive, e o item segue o script;
  - 6 textos traduzidos para PT-BR.
- **Pokémon selvagens:** chão do Ice Path e chão, água e pesca do Mt. Mortar (tabelas do dia).

**Fica para depois:**

- os andares de baixo do Ice Path, com a Kimono Girl;
- o 2F e o B1F do Mt. Mortar, com a pedra de Strength do 1F North.

**Resultado:** 1305 casos aprovados (eram 1283), com as 232 batalhas de rota vencidas. As caminhadas novas entram no Ice Path pela Route 44 e por Blackthorn, no Mt. Mortar pelas três entradas da Route 42, e passam da metade sul para a norte.

**Tempo do teste:** a primeira rodada estourou o limite de 30 minutos que o harness dá ao emulador. A segunda levou 26 minutos no total. O limite passou para 90 minutos, mas vale dividir o teste antes que ele cresça muito mais.

## Hoenn, lote 12: Routes 120 e 121 e Lilycove City

**Mapas novos:** a Route 120, a leste de Fortree (secundário de Fortree, que já cobria a rota); a
Route 121; e Lilycove City. As duas últimas usam o secundário novo `hoenn_pilot_lilycove` (254
tiles), convertido também para as Routes 122 e 123, que vêm depois.

- **Lilycove só com Centro Pokémon:** o Mart de Lilycove é a Loja de Departamentos, que tem porta
  animada própria. Ela fica fechada por enquanto. O instalador passou a aceitar
  cidade sem Mart.
- **Regras novas:**
  - `MB_SHALLOW_WATER` (a praia de Lilycove) tem o mesmo nome no FireRed;
  - `MB_WATER_DOOR` (entradas na água, como o esconderijo da Aqua) vira água do mar, porque essas
    entradas ficam fechadas;
  - as seis variações de `MB_BRIDGE_OVER_POND_*` (a ponte da Route 120) viram normais.
- **Lilycove:** Centro Pokémon do FireRed. A flag é `FLAG_WORLD_MAP_LILYCOVE_CITY` (0x8D7), e a
  cidade é destino de Fly.
- **Treinadores (23, IDs 944–966):**
  - Route 120: Colin, Robert, Lorenzo, Jenna, Jeffrey, Jennifer, Chip, Clarissa, Angelica, Keigo,
    Riley, Callie e Leonel;
  - Route 121: Kate & Joy (batalha dupla), Vanessa, Walter, Tammy, Jessica, Cale, Myles, Pat,
    Marcel e Cristin.
- **Sprite:** a Hex Maniac usa `CHANNELER`.
- **Eventos:**
  - nove itens, com as flags 0x12D–0x135;
  - seis árvores de Cut;
  - a moça do Mt. Pyre e nove moradores de Lilycove;
  - as placas;
  - 95 textos traduzidos para PT-BR.
- **Pokémon selvagens:** grama, água e pesca das duas rotas, e água e pesca em Lilycove, iguais às
  tabelas do Emerald.

**Fica para depois:**

- a Loja de Departamentos, o Museu, o Salão de Concursos, o motel, o porto, o Fã-Clube e as casas;
- a Equipe Aqua e o esconderijo, o rival e os moradores com ramos de história;
- a Gabby e o Ty, o Steven e os Kecleon da Route 120;
- a Safari Zone, a Ancient Tomb e a Scorched Slab;
- as Routes 122 e 123 e o Mt. Pyre.

**Resultado:** 1395 casos aprovados (eram 1305), com as 255 batalhas de rota vencidas, incluindo a dupla Kate & Joy. As caminhadas novas cruzam Fortree → Route 120 → Route 121 → Lilycove e entram e saem do Centro de Lilycove. O teste levou 28 minutos.

## Johto, lote 18: Tohjo Falls e metade norte da Route 26

**Mapas novos:** a caverna das Tohjo Falls (Johto General + secundário de caverna), com as duas
entradas da Route 27, e a metade norte da Route 26 (Johto General + secundário `ViridianCity`, novo
no Johto), ligada à metade sul pela borda.

- **Fechados:** a sala do Giovanni nas Tohjo Falls e o portão da Victory Road.
- **Treinadores (3, IDs 967–969):** Beth, Jake e Joyce, na metade norte da Route 26. O Jake e a
  Joyce ficavam fora do mapa da metade sul no lote 15, e agora entram no lugar certo. Usam +45,
  como os outros treinadores da Route 26.
- **Teste de batalha da Beth:** o time dela tem Gengar (Ghost) e Miltank (Normal). O time de teste
  usa um golpe fixo só, e nenhum atinge os dois: Seismic Toss e Struggle não acertam Ghost, e Night
  Shade não acerta Normal. A batalha nunca terminava. O harness agora deixa de fora da batalha os
  times com Ghost e Normal juntos e lista esses treinadores na saída. Por enquanto, só a Beth. Ela
  continua no teste de conversa.
- **Eventos:**
  - a Heart Scale (flag 0x136);
  - 9 textos traduzidos para PT-BR.
- **Pokémon selvagens:** chão, água e pesca das Tohjo Falls (tabela do dia).

**Fica para depois:**

- a sala do Giovanni;
- o portão e a Victory Road.

**Resultado:** 1404 casos aprovados (eram 1395), com as 257 batalhas de rota vencidas; a Beth ficou de fora da batalha, como explicado acima. As caminhadas novas entram nas Tohjo Falls pelas duas entradas da Route 27 e sobem da metade sul da Route 26 para a norte. O teste levou 31 minutos.

## Hoenn, lote 13: Routes 122 e 123

**Mapas novos:** a Route 122 (o mar em volta do Mt. Pyre, sem eventos) e a Route 123, a leste da
Route 118. As duas usam o secundário de Lilycove, que já cobria estas rotas desde o lote 12. A
Route 122 liga a Route 121 à Route 123 pelo mar.

- **Fechados:** o Mt. Pyre e a casa do Mestre das Berries.
- **Treinadores (15, IDs 970–984):** Wendy, Braxton, Violet, Miu & Yuki (batalha dupla), Cameron,
  Jacki, Kindra, Jonas, Kayley, Ed, Fernando, Alberto, Fredrick, Jazmyn e Davis.
  - O Davis (ID 984) é o primeiro treinador no segundo bloco de flags (0x4BD). A batalha de teste
    dele confere a flag de vitória nesse bloco.
  - A Jazmyn é `COOLTRAINER_2` no Emerald e usa a classe `RS_COOLTRAINER`.
- **Eventos:**
  - Calcium, Ultra Ball, Elixir, PP Up e Revival Herb, com as flags 0x137–0x13B;
  - três árvores de Cut;
  - as placas;
  - 53 textos traduzidos para PT-BR.
- **Pokémon selvagens:** água e pesca na Route 122, e grama, água e pesca na Route 123, iguais às
  tabelas do Emerald.

**Fica para depois:**

- o Mt. Pyre e a casa do Mestre das Berries;
- a menina da Giga Drain, as árvores de berry, as bases secretas e os itens escondidos.

**Resultado:** 1447 casos aprovados (eram 1404), com as 272 batalhas de rota vencidas, incluindo a dupla Miu & Yuki e o Davis. A batalha do Davis confirmou a flag de vitória no segundo bloco. A caminhada nova cruza Route 118 → Route 123. O teste levou 31 minutos.

## 15/11/2026 — Retomada do lote 14 de Hoenn (Codex)

Estado recebido: commit `7972f8d`, lote 13 concluído com 1.447 casos. As alterações
locais do Claude já continham Dewford, Routes 105/106/107 e o Centro Pokémon de
Dewford (cinco mapas), ainda sem resultado de teste registrado. Foram preservadas.

- Conferida a fonte `pret/pokeemerald`, pin
  `731ad5bfd6e6f265508d0efcca0ba42f9dcf5881`, incluindo as conexões de Dewford.
- O lote inclui o tileset secundário de Dewford, porta do Centro, ponto de cura,
  flag de visita/Fly, encontros de água/pesca, 17 treinadores (IDs 985–1001),
  Iron/Protein (flags 0x13C/0x13D), moradores e placas traduzidos.
- Permanecem fechados o Ginásio, as casas, o salão de Dewford, Granite Cave e
  Island Cave. Route 107 termina no limite importado; Route 108 ainda não existe.
- Total registrado nesta cópia: 61 mapas de Hoenn e 74 de Johto (135).

### Divisão da suíte em processos isolados

O teste anterior levava cerca de 31 minutos. `region_runner.py` distribui os mesmos
IDs de casos entre processos mGBA, cada um com sua cópia da ROM em diretório próprio.
Não muda a engine nem os adversários. O runner C aceita início/passo opcionais e
continua aceitando o comando serial antigo. Resultados duplicados são rejeitados;
todos os casos precisam estar presentes e passar pelas verificações existentes.

`REGION_TEST_WORKERS=4` é o padrão; use `1` para serial. Esta execução usa `8`.
Cada processo mantém seu log, inclusive quando falha. Os screenshots conservam IDs
únicos por caso. Nenhum save de usuário ou build distribuída é usado.

Cinco testes do executor cobrem divisão desigual, mais processos que casos, modo
serial, rejeição de zero processos e propagação de erro. Com eles, passaram os
37 testes Python de regiões. Os geradores passaram em `--check`: 9.529 entradas
traduzidas, nenhum fallback; geração das 636 equipes-base consistente.

README atualizado, pois ainda mostrava 15 mapas/162 casos. A validação completa
do lote 14 está em andamento; não declarar o lote aprovado até seu resultado.

Limite explícito: os testes atuais não abordam os treinadores aquáticos por Surf,
nem atravessam as conexões marítimas novas. O caso adicionado pelo lote testa a
entrada e saída do Centro de Dewford. Essa lacuna permanece mesmo se a suíte passar.

### Resultado do lote 14 e da execução dividida

**Aprovado: 1.469/1.469 casos**, com **277 batalhas de rota vencidas** (eram 272).
Os cinco treinadores adicionais exercitados são Foster, Josue, Andres, Elliot e
Ned. Os demais treinadores novos ficam na água e não entram nesses casos.
Passaram também o percurso contínuo dos pilotos (245 operações), save/Continue,
portas do Centro de Dewford e regressões anteriores. Oito processos terminaram
com código zero; todas as verificações consolidadas passaram.

Tempo medido entre `build-path.txt` e `results.json`: 519 segundos (~8min40s),
incluindo cópia/compilação e testes, contra ~31 minutos registrados no lote anterior.
Essa comparação envolve lotes diferentes e não é benchmark controlado.

- Build isolada: `/root/.cache/firered-386/region-pilot-rumgvx2k`.
- Log local: `games/super-fire-red/output/tests/region-batch14-review.log`.
- Resultados: `games/super-fire-red/output/tests/region-pilot-maps/results.json`
  (`status: passed`). Logs individuais: `emulator-worker-1.log` até `-8.log`.
- Mais 37 testes Python e 2 testes nativos de portas aprovados.
- `git diff --check` sem erros. ROM distribuída conserva data de 31/10/2026.

Reprodução no Ubuntu/WSL, a partir da raiz:

```sh
REGION_TEST_WORKERS=8 python3 -u games/super-fire-red/scripts/test_region_pilot_maps.py
python3 -m unittest discover -s scripts -p 'test_*region*.py' -q
python3 scripts/test_field_door_native.py
```

Mantidos os limites acima: não se validou acesso marítimo a Dewford, combate a
nadadores nem campanha completa. O pescador de Dewford tem diálogo, mas o presente
da Old Rod continua fora desta etapa. Main e releases não foram alteradas.

## 15/11/2026 — Cobertura de Surf e conexões marítimas (Codex)

Após fechar o lote 14, foram acrescentados sete cenários ao teste da ROM, sem
alterar a engine ou os mapas. Consultado o script de referência
[pret/pokefirered — Surf](https://github.com/pret/pokefirered/blob/master/data/scripts/surf.inc)
e comparado com o script local.

- Dewford: iniciar em terra, virar para a água, pressionar A, aceitar o diálogo
  normal de Surf, entrar na água e voltar à terra com o direcional.
- Conexões nos dois sentidos: Route 104/105, Route 105/106, Route 106/Dewford,
  Dewford/Route 107, Route 121/122 e Route 122/123.
- `region_water_cases.py` seleciona células sem colisão/objetos a partir dos
  layouts instalados e valida que a célula correspondente do destino é água.
  Correntes, cachoeiras e obstáculos não são tratados como água livre.
- O caso de ativação prepara um Pokémon com Surf e a insígnia necessária. Não
  chama diretamente a special ou o efeito de Surf. As travessias começam sobre
  água; a engine original decide o avatar inicial. Nenhuma transição é forçada.
- Além de mapa e coordenadas, cada etapa confere se o avatar está surfando ou
  desembarcou. A ativação tem timeout explícito, que impede aprovação silenciosa.

Validação completa em andamento. Os casos acima não substituem uma viagem
contínua desde Kanto até Dewford, nem os testes de combate contra nadadores.

### Nadadores e correção de elevação

A revisão de 31 objetos aquáticos encontrou David na Route 109 (objeto de origem
2, posição 12,36) com elevação 3, cercado por água de elevação 1. A importação agora
sobrescreve sua elevação para 1 em `ELEVATIONS`, e o mapa foi regenerado. O ajuste
fica no gerador para não desaparecer numa próxima importação.

Removida a exclusão automática de sprites SWIMMER/_WATER dos testes de conversa
e batalha. O jogador inicia em uma célula aquática adjacente, e o carregamento
original ativa o avatar de Surf. Isso testa a interação/combate local, não o caminho
desde um Centro Pokémon até cada nadador.

Teste regressivo `test_region_swimmers.py`: confere se a elevação dos objetos
aquáticos coincide com o piso ou usa o valor dinâmico 0. Os 31 objetos passaram;
38 testes Python de regiões passaram no total.

A primeira execução da ROM terminou os 1.476 cenários, mas a verificação de falas
falhou porque uma edição deste turno leu o arquivo Python na codificação padrão
do Windows e danificou os literais de apóstrofo/acentos do comparador. Restaurados
os dois literais em UTF-8. Essa rodada não foi marcada como aprovada. Inspeção dos
registros 158–164 confirmou as posições e flags esperadas dos sete casos de Surf.
A rodada completa seguinte inclui os nadadores e todas as verificações corrigidas.

### Resultado final de Surf/nadadores — 15/11/2026

**1.537/1.537 casos aprovados**, incluindo **307 batalhas de rota vencidas**.
Em relação ao lote anterior: sete casos de Surf, 31 conversas aquáticas e 30
batalhas adicionais (a dupla Lisa & Ray conta como uma batalha). David passou na
interação e batalha depois da correção de elevação. As seis fronteiras marítimas
foram atravessadas nos dois sentidos; o caso de Dewford ativou Surf por diálogo
e desembarcou. Capturas desse caso também foram inspecionadas visualmente.

Continuam aprovados o percurso contínuo dos pilotos (245 operações), save/Continue
em três locais e as demais verificações anteriores. A rodada durou 534 segundos
(~8min54s) desde a criação da build isolada até o resultado, com oito processos.
38 testes Python aprovados, incluindo o novo teste regressivo de elevação.

Evidência local (ignorada pelo Git):
- `games/super-fire-red/output/tests/region-surf-trainers.log`;
- `games/super-fire-red/output/tests/region-pilot-maps/results.json` (`passed`);
- `map-case158-step0.png` (Surf) e `map-case158-step1.png` (desembarque), na mesma pasta.

Reproduzir com `REGION_TEST_WORKERS=8 python3 -u games/super-fire-red/scripts/test_region_pilot_maps.py`
no Ubuntu/WSL. O mesmo comando executa todos os casos, incluindo os novos.

Limites: os nadadores são abordados a partir de uma célula próxima; os casos de
fronteira começam na água. Não se percorreu toda a costa desde Kanto nem a campanha
completa. Beth de Johto ainda fica fora da batalha pelo time com Ghost e Normal
incompatível com o golpe fixo do fixture; sua conversa continua testada. Não foram
alterados times, dano ou dificuldade para obter vitória nos testes.


## 17/11/2026 — Hoenn lote 15: Route 108

Na branch `codex/firered-johto-hoenn`, instalada a Route 108 (60 × 20),
com conexões recíprocas à Route 107 e à Route 109. O deslocamento vertical
−40 da conexão para a Route 109 foi preservado. Total: 136 mapas de expansão
(62 Hoenn, 74 Johto). IDs de mapas existentes foram preservados; o novo foi
acrescentado ao final do grupo.

Fonte consultada no GitHub e reutilizada localmente: [pret/pokeemerald,
Route108](https://github.com/pret/pokeemerald/blob/731ad5bfd6e6f265508d0efcca0ba42f9dcf5881/data/maps/Route108/map.json),
commit `731ad5bfd6e6f265508d0efcca0ba42f9dcf5881`.

### Conteúdo e limites

- Seis treinadores, com primeira batalha e conversa após vitória. IDs 1002–1007;
  1008 treinadores no total, abaixo do limite atual de flags (1051).
- Star Piece na ilha, com flag persistente própria `FLAG_0x13E`.
- Encontros de Surf e pesca importados do Emerald. A distribuição dos 386
  Pokémon em Kanto permanece validada pelo gerador de encontros.
- 18 falas traduzidas para PT-BR; localização regenerada com 9.547 entradas
  e nenhuma entrada recusada pelo gerador.
- Abandoned Ship sem warp enquanto seu interior não estiver instalado.
  Rare Candy oculto e Match Call/revanche do Cory não foram importados.
- Times mantêm espécies/formato da fonte e +60 níveis, como os lotes geográficos
  vizinhos. Ainda precisam da revisão competitiva geral para duplas.

| Treinador | Time instalado |
|---|---|
| JEROME | Tentacruel 86 |
| TARA | Horsea 85, Marill 85 |
| MATTHEW | Carvanha 86 |
| MISSY | Goldeen 86 |
| CAROLINA | Manectric 84, Swellow 84, Manectric 84 |
| CORY | Wingull 84, Machop 84, Tentacool 84 |

### Gráficos e regressões

A primeira associação ao tileset de Dewford estava incorreta: o teste de
metatiles detectou três IDs sem gráficos. O layout original usa Slateport.
Recompactar SlateportCity + Route109 + Route108 exigiria 421 tiles secundários,
acima do limite de 384; foi criado `gTileset_HoennPilotRoute108`, uma cópia
compacta de Slateport específica para a rota, com 48 tiles secundários.
O conversor verificou 271.872 comparações de pixels RGBA sem divergência e
nenhum metatile vazio no conjunto final. Os tilesets anteriores foram preservados.

O comportamento Emerald `MB_STAIRS_OUTSIDE_ABANDONED_SHIP` foi convertido para
piso normal, mantendo colisão/elevação e sem o comportamento de ponte exclusivo
do Emerald; o acesso ao navio não está ativo.

38 testes Python de regiões e 2 testes nativos de portas passaram no WSL.
O novo teste de exportação de paletas elevou a suíte Python para 39 testes, todos aprovados.
Foi necessário instalar `python3-pil` no ambiente WSL atual; a primeira execução
sem Pillow falhou na importação dos testes gráficos e não contou como aprovação.
A suíte instrumentada terminou com aprovação das duas novas fronteiras nos dois sentidos.

Artefatos de importação: `docs/map-audits/hoenn-batch15.json`,
`hoenn-batch15-attributes.json` e `hoenn-tilesets-route108.json`.
ROM distribuída, release e branch `main` não foram atualizadas.

A build inicial detectou ausência das paletas 13–15: o conversor escrevia só
13 arquivos, enquanto o cabeçalho da engine referencia 16. Corrigido o gerador
para preencher os bancos não usados com preto e acrescentado teste regressivo.
A execução que falhou na compilação não foi considerada aprovada.

Auditoria independente do atlas efetivamente instalado:
`audit_hoenn_layout_pixels.py` comparou os 1.200 blocos da Route 108,
307.200 pixels, colisões e elevações com o Emerald: nenhuma divergência.
Relatório: `docs/map-audits/hoenn-route108-pixels.json`. A prévia estática
foi inspecionada em `games/super-fire-red/output/tests/route108-static.png`.
Essa auditoria não inclui sprites, animação, scripts ou jogabilidade.

Comando para reproduzir a auditoria de pixels:

```sh
python scripts/audit_hoenn_layout_pixels.py --source ../map-references/pokeemerald --map Route108 --report docs/map-audits/hoenn-route108-pixels.json --preview games/super-fire-red/output/tests/route108-static.png
```

Reprodução da importação (usar diretório de staging novo na primeira etapa):

```sh
python scripts/prepare_region_pilot.py --source ../map-references/pokeemerald --maps Route108 --out .build/region-pilots/hoenn-batch15 --report .build/region-pilots/hoenn-batch15.json
python scripts/convert_hoenn_tilesets.py --source ../map-references/pokeemerald --secondary slateport --maps Route108 --primary-out .build/region-pilots/hoenn-batch15-primary --secondary-out games/super-fire-red/data/tilesets/secondary/hoenn_pilot_route108 --report docs/map-audits/hoenn-tilesets-route108.json
python scripts/install_hoenn_batch2.py --references ../map-references --staged .build/region-pilots/hoenn-batch15 --game games/super-fire-red --report docs/map-audits/hoenn-batch15.json --batch 15
python scripts/convert_hoenn_batch1_attributes.py --source ../map-references/pokeemerald --batch 15 --report docs/map-audits/hoenn-batch15-attributes.json
python scripts/install_pilot_events.py --references ../map-references --game games/super-fire-red --report docs/map-audits/pilot-events.json
python scripts/import_region_encounters.py --references ../map-references
python games/super-fire-red/scripts/balance_trainers.py
python games/super-fire-red/scripts/balance_encounters.py
python scripts/region_pilot_ptbr.py
python games/super-fire-red/scripts/generate_locale.py
```

Os registros do tileset e os IDs de treinador fazem parte do código versionado;
esses comandos regeneram os dados a partir deles. O relatório de atributos
registra somente o delta da execução (entradas já preenchidas são preservadas).

## Resultado do lote 15 de Hoenn em 17/11/2026

A Route 108 conecta as Routes 107 e 109. A expansão soma 62 mapas de Hoenn
e 74 de Johto. Passaram 1.552/1.552 cenários da ROM isolada, 39 testes Python
e 2 testes nativos de portas. Os nove casos de Surf incluem oito fronteiras
nos dois sentidos. O percurso contínuo de 245 operações cobre os pilotos.
A viagem completa pela costa e as campanhas ainda precisam de validação.
O navio permanece fechado. A batalha de Beth em Johto segue fora da suíte.

Resultados locais em `games/super-fire-red/output/tests/region-batch15.log`
e `games/super-fire-red/output/tests/region-pilot-maps/results.json`.

### Continuidade da costa de Dewford

Antes de gerar os nove casos de Surf, a suíte agora verifica se há um caminho
de água conectado entre as margens de Dewford e da Route 109 pelas Routes 107
e 108. A busca evita as posições iniciais dos NPCs e exige conexões recíprocas.
O teste passou nos mapas instalados e detectou uma barreira simulada na coluna
30 da Route 108. Os sete casos anteriores mantiveram as mesmas entradas e saídas.
A verificação estática foi executada separadamente após os 1.552 cenários.
Ainda falta navegar pelo trecho inteiro em uma única sessão no emulador.

### Revisão das margens de Dewford e Slateport

A busca anterior aceitava ilhotas desconectadas das cidades. A nova busca exige
terra conectada à saída do Centro de Dewford (2,11), água contínua pelas Routes
107–109 e desembarque ligado à saída do Centro de Slateport (19,20), incluindo
a conexão recíproca ao norte da Route 109. Os 41 testes Python passaram.
Os controles negativos isolam cada Centro ou interrompem a Route 108.

Percurso candidato para o emulador em 164 passos, ainda sem validação contínua:
partir de (19,10) em Dewford, ativar Surf para cima, seguir 137 passos à direita
e 26 para cima até (16,23) na Route 109. O caminho cruza linhas de visão.
A busca não simula treinadores em movimento, batalhas ou o diálogo de Surf.
Os 1.552 cenários da rodada anterior continuam sendo a última evidência de ROM.

## Travessia contínua aprovada no mGBA

[De Dewford a Slateport](DEWFORD_SLATEPORT.md) em 234 passos e oito capturas.
A primeira tentativa parou no passo 180 diante da cadeira de elevação 4 em
(20,13) na Route 109. O planejador passou a usar piso de elevação 0 ou 3
após desembarcar. A segunda tentativa chegou a (19,20) em Slateport.
A posição inicial é preparada em Dewford. A viagem usa Repel e treinadores
já derrotados. Passaram também 42 testes Python. A suíte de 1.552 cenários
é de uma execução anterior. Veja a [revisão visual](QUALIDADE_VISUAL.md).

## Route 108 e renderização do PC

Rare Candy oculto em (38,14), flag 0x4A7. Os casos 404 e 405 no mGBA
confirmaram coleta de uma unidade e nenhuma duplicação com a flag ativa.
A persistência após recarregar o save ainda precisa de teste. Passaram
48 testes regionais. O port Linux passou em cinco cenários em cada modo
de imagem, incluindo carregamento da mesma cópia de um save de campanha.

## Inventário da expansão após a travessia com batalhas

| Região | Mapas registrados | Conexões direcionais | Warps | Mapas com tabela de encontros | Objetos de treinador |
|---|---:|---:|---:|---:|---:|
| Johto | 74 | 66 | 196 | 35 | 111 |
| Hoenn | 62 | 78 | 111 | 29 | 212 |

Contagem em `games/super-fire-red` pelos nomes com prefixos `Johto_` e
`Hoenn_` nos grupos de `data/maps/map_groups.json`. Para cada `map.json`,
somam-se `connections`, `warp_events` e objetos com `trainer_type` diferente
de `TRAINER_TYPE_NONE`. Há dois treinadores enterrados em Hoenn. Objetos
podem compartilhar equipes. Os encontros contam valores distintos de
`row.map` em `hack-data/region_pilot_encounters.json`.

Seguindo conexões e destinos de warp dentro de cada região a partir de
New Bark e Littleroot, o grafo alcança os 136 mapas registrados. Essa
verificação ignora colisões, bloqueios de história, requisitos de HMs e
a posição de chegada. Não há percentual confiável de campanha concluída.

- **Johto** inclui as rotas numeradas de 26 a 27 e de 29 a 46. Faltam a
  Rota 28, o interior do Parque Nacional além do portão, as Ilhas Redemoinho
  e a continuação de cavernas como Ice Path e Union Cave além do 1F.
- **Hoenn** inclui as rotas 101 a 123. Falta o arco marítimo das rotas
  124 a 134, incluindo acessos a Mossdeep, Sootopolis, Pacifidlog e Ever
  Grande. Granite Cave também está ausente.
- Ambas as regiões ainda carecem de interiores de ginásios e de uma
  campanha completa validada desde Kanto.

O [teste de ida e volta](DEWFORD_SLATEPORT.md) passou no mGBA em 506
movimentos com Repel e em 514 com 22 vitórias (9 treinadores e 13 selvagens).
A equipe e o acesso a Surf foram preparados. A [persistência do Rare
Candy](ROUTE108_HIDDEN_ITEM.md) passou após salvar e continuar na Rota 108.
Na Rota 109 há evidência de coleta de seis itens, sem recarga individual.

## Marcador de posição e cobertura de rotas

A contagem por número de rota considera 26 a 48 em Johto e 101 a 134
em Hoenn. Johto tem 20 de 23 e Hoenn tem 23 de 34. São 43 de 57 (75,4%).
A metade norte da Rota 26 não acrescenta uma rota. A métrica exclui cidades,
interiores, cavernas, eventos e testes de acesso. Não mede a campanha.

A projeção do marcador foi verificada nas 197.621 coordenadas dos 136 mapas
registrados com `scripts/test_region_markers.py`. As duas metades da Rota 26
compartilham a mesma faixa vertical. Em Ilex Forest, Dark Cave e Rota 114,
o marcador evita células externas ao contorno do local. Petalburg Woods
e Rusturf Tunnel usam a posição correspondente nas Rotas 104 e 116.

O mGBA gerou cinco pares de capturas isoladas em `output/markers/` sem o
acompanhante. Foram conferidos Petalburg Woods, Ilex Forest, Rota 114 e
ambos os lados da transição da Rota 26. Essa verificação do menu é separada
dos testes de caminhada e Surf.

## Integração de Johto e Hoenn na main

**A expansão exige um novo jogo.** Saves e estados de emulador de versões anteriores são incompatíveis. Guarde os arquivos antigos separadamente e escolha **NEW GAME**.

- A expansão registra 493 mapas e 1.397 saídas. A [Rota 114](map-audits/region-interiors.md) liga a casa do pesquisador ao túnel e ao Desert Underpass.
- Elm e Birch indicam onde retomar a pesquisa na outra região. Ao concluir os dois arcos de pesquisa, os professores compartilham pistas de Jirachi e Mew. As pistas não alteram os requisitos dos [encontros](map-audits/legendary-access.md).
- Pikachu, Chansey, Kangaskhan e Doduo ganharam [saltos nas curvas](FOLLOWER_CORNER.md).
- A integração atualiza o código. A validação das duas campanhas em sequência e a publicação de uma nova versão permanecem pendentes.

No mGBA, os relatórios dos professores passaram em 14 situações por idioma. O teste comparou o texto dos dois laboratórios em cinco etapas compartilhadas. Os 37 casos anteriores em PT-BR também passaram. A compilação integrada iniciou por 900 quadros. Os testes usam cenas preparadas. O histórico anterior à integração continua registrando as regras da época.

## Após a prévia v0.6.0-preview.1

A [missão do farol, o diário de bordo e a Trick House](map-audits/region-interiors.md#farol-diário-de-bordo-e-trick-house) ampliaram os eventos de Johto e Hoenn. A Rota 110 ganhou dois interiores e seis saídas registradas. Quatro acompanhantes receberam ajustes nas curvas. O mGBA iniciou a compilação integrada por 900 quadros. A suíte regional local executou 58 testes, com 56 aprovados e dois ignorados. As campanhas completas continuam pendentes.

## Poço Slowpoke, Rota 121 e encontros especiais

O percurso de Ampharos passou em 590 comandos contínuos após a correção das Rotas 40 e 41. A expansão chegou a 496 mapas. Consulte [interiores](map-audits/region-interiors.md), [seguidores](FOLLOWER_CORNER.md) e [testes de Alpha, hordas e raids](RAIDS_HORDAS_ALPHA.md). A prévia v0.6.0-preview.1 permanece inalterada.

## Fiery Path, Ecruteak e persistência dos Alphas

A expansão registra 222 mapas de Johto e 275 de Hoenn. Foram validados o [retorno do marinheiro e a travessia da Rota 112](map-audits/region-interiors.md#ecruteak-e-fiery-path), a [persistência dos Alphas](RAIDS_HORDAS_ALPHA.md#persistência-no-pc-e-na-evolução) e os passos de quatro seguidores. A compilação integrada iniciou no mGBA por 900 quadros. Dos 60 testes regionais, 58 passaram e dois foram ignorados. A prévia publicada permanece inalterada.

## Pokémon G World e abertura da Safari Zone de Hoenn

O projeto passou a se chamar Pokémon G World e o repositório mudou para `matheus013/pokemon-g-world`. Os caminhos internos dos saves e configurações do PC permanecem iguais. O nome novo aparece na abertura e na seleção de modo. A meta da versão 1.0 são as três regiões iniciais. Depois será acrescentada uma região por expansão.

A branch chegou a 504 mapas de expansão com o [boletim e a Safari Zone](map-audits/region-interiors.md#safari-zone-de-hoenn-e-boletim-costeiro). O guia passou a ler também as 76 tabelas regionais. A compilação GBA foi verificada no mGBA. Dos 60 testes regionais, 58 passaram e dois foram ignorados.

## Resgate no farol, Safari de Hoenn e iniciais de Kanto

- O [resgate de Olivine](map-audits/region-interiors.md#safari-zone-de-hoenn-e-boletim-costeiro) passou em 20 cenas preparadas em inglês e português. Falta percorrer a sequência completa entre as cidades.
- O mGBA repetiu o circuito de 464 comandos. Testes separados de bicicleta, duração da isca e Rock Smash cobriram trilho, rampa e batalhas com Geodude e Shuckle. A interface passou a exibir “BOLAS SAFARI” e “Restam 29”. Doze casos de saída em Johto, sul de Hoenn e casa de descanso verificaram o menu e os resultados simulados de tempo e bolas.
- Os [acompanhantes](FOLLOWER_CORNER.md) chegaram a 30 espécies direcionais. Restam 356 com ícone. A auditoria de IDs preservou 48 grupos e 761 posições de layout. A geração dos guias conferiu 601 tabelas de métodos e 200 mapas de encontros.
- Build local com 16.764.796 bytes de ROM usados, EWRAM em 95,24% e IWRAM em 91,02%. Inicialização de 900 quadros. O teste de inicialização não valida a campanha.

## Balsa Olivine–Lilycove e transmissor reserva

- [Percurso pelo farol e Rota 124](map-audits/region-interiors.md#resgate-pela-rota-124) em 412 passos. A correção da altura do píer também entrou no instalador de Lilycove. A viagem começou com pré-requisitos preparados e não avaliou batalhas.
- [Transmissor reserva](map-audits/region-interiors.md#transmissor-reserva) em Mahogany e Hoenn. A localização chegou a 10.058 entradas. Seis evoluções receberam poses direcionais.
- Build local com 16.768.820 bytes usados, 95,24% de EWRAM e 91,02% de IWRAM. Inicialização por 900 quadros. Auditoria de mapas sem mudanças de IDs. Suíte regional com 58 testes aprovados e dois pulados, mais sete testes aprovados no contêiner.

## Transmissor, Ovo Misterioso e famílias iniciais

- [Missão contínua do transmissor](map-audits/region-interiors.md#transmissor-reserva) e [estudo do ovo](map-audits/region-interiors.md#ovo-misterioso). O trecho isolado de Mahogany ao porto de Lilycove também passou em 351 passos.
- Acompanhantes direcionais em 54 das 386 espécies. Localização com 10.068 entradas. Auditoria com 48 grupos e 761 posições de layout preservados.
- A build usa 16.778.080 bytes, 95,24% de EWRAM e 91,02% de IWRAM. O Makefile completa a imagem até 32 MiB. A inicialização passou em 900 quadros. A suíte regional teve 58 testes aprovados e dois ignorados, mais sete aprovados no contêiner.
- Com Floating IPS ff216a75, o BPS local de 2.127.834 bytes reconstruiu a imagem expandida. O IPS foi conferido em uma imagem de teste de 16 MiB com um byte alterado. Nenhuma release publicada.

## Eclosão, registro da Liga e transmissão em Goldenrod

- [Ovo Misterioso e registro](map-audits/region-interiors.md#ovo-misterioso) com testes separados para a viagem do ovo e as cinco batalhas da Liga. A mensagem de nascimento passou a usar “saiu do OVO”.
- Acompanhantes direcionais em 67 espécies. Localização com 10.076 entradas e auditoria sem mudanças nos IDs de mapas.
- ROM com 16.785.100 bytes usados, EWRAM em 95,24% e IWRAM em 91,02%. Inicialização de 900 quadros. A suíte regional registrou 58 testes aprovados e dois pulados. Mais sete passaram no contêiner.

## Percurso da Liga a Goldenrod e pistas dos laboratórios

- [Travessia pelo porto de Lilycove](map-audits/region-interiors.md#do-hall-da-fama-a-goldenrod) em 1.449 comandos sem reposicionar o personagem. A preparação inicial incluiu vitórias e pré-requisitos. A etapa do DJ passou a indicar a base correspondente ao progresso do transmissor.
- Doze espécies com poses direcionais, total de 79. Localização com 10.078 entradas. A auditoria preservou 48 grupos e 761 posições de layout.
- ROM com 16.790.852 bytes usados, EWRAM em 95,24% e IWRAM em 91,02%. Inicialização de 900 quadros. A suíte regional passou em 58 casos com dois pulados, além de sete no contêiner.

## Partida nova em Pallet e saídas de Vermilion com encontros ativos

- [Cobertura da campanha](CAMPAIGN_TEST_RESULTS.md) em três partidas. Repetição de 74.462 quadros aprovada na build anterior e na integrada. Testes de Johto e Hoenn com equipes preparadas, sem repelente, totalizando 29 batalhas. Nenhum bloqueio confirmado nesses trechos. Falta concluir Kanto e seguir com o mesmo save.
- Vinte espécies de sete famílias de tipo Planta. Cobertura direcional de 99 espécies. A galeria local incluiu 86 capturas e o histórico reuniu 675. Nenhuma das 761 imagens estava totalmente preta.
- Build com 16.799.996 bytes de ROM usados, EWRAM em 95,24% e IWRAM em 91,02%. A auditoria preservou os IDs de mapa. A suíte regional passou em 58 casos com dois pulados, mais sete no contêiner.

## Etapa 78 — Floresta, acompanhantes e pós-jogo

Build de produção com 249.660 bytes de EWRAM, 29.824 de IWRAM e 16.805.072 de ROM. Boot de 900 quadros aprovado. [Campanha](CAMPAIGN_TEST_RESULTS.md) até a floresta com Continue real e [110 acompanhantes direcionais](FOLLOWER_CORNER.md). O [plano de pós-jogo](POSTGAME_1_0.md) reúne dez análises de design. Nenhum evento novo desse plano entrou na ROM.

## Etapa 79 — Pewter e boletim de Slateport

A [campanha](CAMPAIGN_TEST_RESULTS.md) avançou até o Centro de Pewter. A build com Ledyba, Ledian, editor de EVs corrigido e [investigação de Slateport](POSTGAME_1_0.md) ocupou 16.807.704 bytes de ROM, 249.660 de EWRAM e 29.824 de IWRAM. Boot aprovado por 900 quadros. Os 26 testes do boletim usaram cenários preparados. A missão ainda precisa ser alcançada na partida de Pallet.

## Etapas 80 e 81 — Três portos e versão nativa

Brock vencido na quinta tentativa. A campanha está pausada em Mt. Moon. O último save em disco fica na Rota 4. [Boletins](POSTGAME_1_0.md) de Slateport, Olivine e Vermilion com homenagem em Goldenrod. Foram 78 casos isolados em dois builds e dois idiomas. A placa de Vermilion antes da missão mantém o inglês original. Acompanhantes direcionais em 116/386 espécies. scripts/gallery_campaign81.py reúne as duas etapas e capturas de PC.

Build GBA de 16.812.856 bytes antes do preenchimento, EWRAM 95,24%, IWRAM 91,02%, boot aprovado em 900 quadros. [Compilação nativa](NATIVE_BUILD.md) conferida em Windows e Linux com os seis testes por plataforma. Arquivos privados e binários ficam locais.

## Etapa 82 — Contratos e combate de Slateport

Contratos repetíveis na Rota 121 e confronto alternativo com Sharpedo em Slateport. No mGBA, 20 cenários de diálogo e dois combates de contrato aprovados. Outros 16 casos de Slateport passaram, incluindo vitória sem captura e recusa. Os cenários são preparados e não substituem o percurso desde Pallet. A placa original do porto de Vermilion entrou na tabela PT-BR. A checagem técnica passou em 10.124 entradas. A revisão linguística completa está pendente.

Paras e Parasect elevam a cobertura a 118/386. A galeria local da etapa traz 44 imagens. Boot GBA de 900 quadros, ROM antes do preenchimento de 16.815.356 bytes, EWRAM 95,24% e IWRAM 91,02%. Windows e Linux compilados com a mesma referência GBA 83c477847996432951a1e60c7703e62ee202b8391c18035443e957668f5aa2b1. Seis testes por plataforma passaram, incluindo gravação e recarga do save de Brock. Os novos eventos não foram percorridos no PC.

A regressão do enigma original de Slateport passou em mais 26 casos, somando 64 testes isolados de eventos nesta etapa. Captura e fuga contra Sharpedo continuam sem verificação direta.

## Etapa 83 — Dois relatórios e parceria na Devon

O [epílogo conjunto](POSTGAME_1_0.md#etapa-83) liga New Bark, Littleroot, Goldenrod e a Sala da Fama de Hoenn. Foram aprovados 36 cenários de test_homecoming.py, incluindo as duas ordens de visita, a recusa das duas homenagens e a recarga de uma dedicatória. O teste test_radio_desk.py cobriu as oito orientações nos dois idiomas e conferiu que o guia não alterou as variáveis. O teste test_devon_partner.py passou em 20 cenários, com sprite e ícone, ordem dos sensores, reinício e recarga após o prêmio. O teste de recarga no meio do puzzle ainda está pendente.

As 72 verificações de eventos usaram cenários isolados no mGBA. Ainda falta chegar ao epílogo na campanha contínua. A galeria da etapa inclui 57 capturas, das quais 32 comparam Surskit e Masquerain. A tabela de PT-BR passou na conferência de 10.153 entradas. Boot GBA de 900 quadros aprovado. ROM antes do preenchimento com 16.820.848 bytes, EWRAM 95,24% e IWRAM 91,02%.

Windows e Linux nativos da etapa 83 passaram em 6/6 testes cada (abertura, Normal, Hardcore, Randomizer, importação e ciclo de gravação e leitura). Ambos os builds registram o SHA-256 da ROM GBA `40bcea2a4c08b7d45359fc8e8a9ed9c33fa9a2d11ec728f12a0cb82dad4b20f9`. Os testes de PC ainda não cobrem o epílogo nem os sensores da Devon.

## Etapa 84 — Pistas da torre e curvas em voo

A recepção indica o 5F no estágio 18. No estágio 19, o DJ direciona o jogador conforme os relatórios já entregues. O teste estático cobre os destinos do 5F. O mGBA validou oito cenários isolados da recepção em PT-BR. O percurso completo até o DJ ainda precisa de validação.

Spearow vira a seis pixels do destino e Fearow a dez. A comparação com a v0.6.0 usa as poses existentes. O teste de curva com `--bank sparrows` registra as duas espécies, e `scripts/gallery_campaign84.py` compara capturas locais, omitindo quadros idênticos. A cobertura segue em 120 de 386 espécies.

O GBA passou em 900 quadros. Windows e Linux registraram o mesmo SHA-256 do GBA, `6591436d0bb6ea8236764374661a81452084911112b2b5a857d5e76bf1d668ef`. Ambos passaram nos seis testes de abertura, Normal, Hardcore, Randomizer, importação e gravação com releitura. Esses testes não cobrem a campanha completa.

## Etapa 85 — Cerulean, Olivine e curvas das aves

A campanha da etapa 79 chegou a Cerulean pela Rota 4, sem teleporte. O jogador voltou após a derrota para Miguel e obteve o Helix Fossil na segunda tentativa. O [registro da campanha](CAMPAIGN_TEST_RESULTS.md) separa esse percurso dos ensaios em cenas preparadas.

O marinheiro de Olivine indica o terminal no Hall de Hoenn e reage à homenagem escolhida. O mGBA executou quatro situações em Olivine e oito na Radio Tower, em inglês e português, totalizando 24 casos isolados. Foi necessário aguardar o fim do diálogo inicial mais longo em inglês. A validação estática de continuidade passou em quatro testes.

Cinco aves foram comparadas em sete quadros de curva cada. A [descrição do movimento](FOLLOWER_CORNER.md) explica a validação. O gerador local `scripts/gallery_campaign85.py` usa as pastas `field85pre`, `field85post`, `olivine85pt` e `campaign85` dentro de `output/`. A galeria mantém as comparações de movimento separadas das cenas de teste e do percurso da campanha.

A ROM de desenvolvimento passou no teste de 900 quadros e tem SHA-256 `7e5c6a202b984417733b560ee3f634649b2630ee5a0e6da4a69f1ab932222152`. Após a interrupção da VM, os builds nativos reutilizaram a árvore preparada na etapa 84, atualizando o código do acompanhante e o script de Olivine. Windows e Linux compilaram 309 unidades C e 361 de dados por plataforma. Os hashes dos executáveis conferem com os relatórios dos seis testes aprovados em cada plataforma. A campanha contínua ainda não foi reproduzida nesses executáveis.

## Etapa 86 — Reações de campo e suporte a folhas maiores

A conversa por B + A usa textos próprios. O mGBA executou quatro cenas em Dewford, com amizade 70 e 220 em dois idiomas, e confirmou a retomada do movimento. Uma segunda execução com uma figura geométrica de 32×32 confirmou a área de desenho. Os demais contextos de diálogo e a posição de arte definitiva em 32×32 ainda dependem de validação. A galeria local é gerada por `scripts/gallery_campaign86.py`.

O inventário continua em 120 espécies de 16×16 e nenhuma com três poses de 32×32. Passaram os seis testes sintéticos do validador e o teste de cobertura. O boot do GBA completou 900 quadros. Os builds incrementais Windows e Linux passaram nos seis testes por plataforma com a cópia do save de Cerulean. SHA-256 do GBA usado nos dois builds: `47986ead4d3ac81b4368986ec91e040c0ead8f66b39ec1e71356ddc59af2621a`.

## Etapa 87 — Pacote local de acompanhantes e itens

O [guia do pacote](MERRP.md) descreve a instalação e as decisões de compatibilidade. A curva em Dewford foi executada em dois builds de teste no mGBA. Foram conferidos 16 instantes por espécie, com todas as 386 espécies usando o quadro de 512 bytes esperado na versão nova. A galeria compara dois instantes de cada execução, totalizando 1.544 imagens. A inspeção visual foi amostral. A mudança de prioridade evita que o telhado esconda o acompanhante durante a curva testada.

O boot de 900 quadros passou. A ROM GBA de desenvolvimento tem SHA-256 `35d4b3f5a2c46c3a1152728e73e3a138e1532871f35d1967e0a0e2d19c021b52`. A sequência de 1.351.680 bytes do pacote foi localizada integralmente na ROM e nos dois executáveis nativos. Os testes incrementais de Windows e Linux passaram em seis casos por plataforma, com uma cópia do save de Cerulean. As cenas isoladas de conversa em Dewford cobriram dois valores de amizade em dois idiomas. Os três testes dos itens regionais verificam os scripts estaticamente. Falta confirmar as entregas e a recuperação com mochila cheia no percurso normal.

## Etapa 88 · Acompanhantes

A distância ao norte considera a altura das duas poses. A correção de paletas remove o magenta visível de Togetic. Foram conferidas 413 folhas de seis quadros nas duas paletas, sem a cor 0x7C1F nos índices opacos usados. SHA-256 local de partners.4bpp `5d0313304f8622b224bd226e7b58f6d02b7e44cd0e9e8a4ec0ff655ef4758225`.

O comando `python scripts/gallery_campaign88.py` usa capturas locais de checked87 e test88 em output. Compara os quadros 0 e 6 em Dewford para Steelix, Rayquaza, Togetic, Dratini, Azurill e Pikachu. Faltam os demais terrenos, direções e revisão visual de variantes shiny.

## Etapa 89 · Pistas regionais e curvas

As cinco pistas de Violet acompanham o rádio até o Lake of Rage. As seis de Slateport cobrem sete estados, do estaleiro até a viagem a Goldenrod. Nenhuma altera progresso. O gerador preserva os dois textos do Mapa Antigo.

Execute `python -B scripts/gallery_campaign89.py` com as capturas locais de output/test88 e output/test89. São 16 pares de quadros de seis espécies no mGBA em Dewford. A galeria não valida todos os terrenos. [Referências e backlog](GITHUB_REFERENCES.md).

Testes pontuais da etapa 89 passaram para a inicialização de 900 quadros no GBA e seis casos em cada port nativo (Windows e Linux). SHA-256 do GBA nos dois manifestos `6ec76e209129a2e89f420c10b2d3f7674103ed3c862ff3b25772fa64d071416a`. As verificações dos diálogos foram estáticas.

## Etapa 90 · Memórias de Johto e Hoenn

- Violet. Após restaurar a rádio, vencer o administrador e capturar o Gyarados vermelho, converse com o aluno. A entrevista concede três Dive Balls uma vez. Recusa e falta de espaço permitem repetir. A transmissão usa 0x4AF, reservado mesmo com o nome FLAG_UNUSED_0x4AF.
- Museu Oceânico de Slateport. A partir do estágio 17, interaja com a placa no térreo (2,7). Assinar muda o texto da placa e a reação externa de um morador. Reservado 0x145. As escolhas são independentes.
- Referências de cenário [Radio Tower em Crystal](https://github.com/pret/pokecrystal/blob/master/maps/RadioTower5F.asm) e [Slateport em Emerald](https://github.com/pret/pokeemerald/blob/master/data/maps/SlateportCity/scripts.inc). Os eventos foram escritos para os estados do G World. Os movimentos usam as folhas locais do Merrp e os grupos de movimento existentes.
- Testes pontuais com `python -B -m unittest scripts.test_violet_broadcast scripts.test_reef_plaque scripts.test_stern_watch scripts.test_check_partner_sheet` passaram em 12 casos. Além das verificações por script, os dois eventos foram exercitados no mGBA conforme abaixo.
- Galeria com `python -B scripts/gallery_campaign90.py`, usando output/before90 e output/after90 locais. O mGBA gerou oito pares por espécie em Dewford. 48 dos 80 pares diferem, com o quadro inicial preservado para as dez espécies. Reprodução lenta para inspeção, sem representar a taxa de quadros real.
- GBA iniciado por 900 quadros. Windows e Linux passaram em seis casos cada. Os dois manifestos apontam para a ROM SHA-256 `06beb5520d8255069ff4c4117143aacff5f752e1bb4fa9c28c3407fb1e26b703`. Campanhas e balanceamento continuam no backlog.

### Escolhas no mGBA

Em uma cópia de compilação descartável, execute `python3 -B games/super-fire-red/scripts/test_regional_memories.py /caminho/da/copia`. Este teste instrumenta o jogo. Seis casos passaram em PT-BR, com recusa, aceite e retorno já marcado em cada local. O teste abre a conversa, verifica o controle ao sair, a flag e a presença de três Dive Balls somente no aceite de Violet. O ponto de interação do aluno fica a oeste, em (27,25). A posição ao sul fica na água.

Os estados foram preparados separadamente. Ainda falta verificar a persistência após reiniciar com um save real. Para incluir as seis capturas adicionais na galeria, copie os PNGs de memories-pt para output/mem90 antes de executar o gerador.

## Etapa 91 · Retorno ao Lago da Fúria e treino no estaleiro

O pescador encaminha à entrevista após a captura, a restauração do rádio e a derrota do administrador Rocket. Após a entrevista, ele comenta a gravação enviada à escola. No estaleiro de Slateport, o engenheiro reconhece a assinatura do museu após o resgate e oferece um treino repetível sobre os sinais de navegação. As respostas preservam os estados de progresso. Referências de cenário [Lake of Rage](https://github.com/pret/pokecrystal/blob/master/maps/LakeOfRage.asm) e [Stern’s Shipyard](https://github.com/pret/pokeemerald/blob/master/data/maps/SlateportCity_SternsShipyard_1F/scripts.inc).

A suíte test_regional_memories.py passou em dez casos de mGBA com estados preparados. As capturas de convite e gravação e de ambas as respostas do treino são distintas e foram conferidas em PT-BR. São 14 testes unitários aprovados. Falta verificar a persistência dos eventos após reiniciar com save real.

O gerador scripts/gallery_campaign91.py usa as capturas locais before91, after91 e mem91 dentro de output. O Chrome abriu a galeria com 14 espécies e quatro diálogos. Mudaram 46 de 112 pares de quadros em Dewford, preservando os 14 quadros iniciais. O teste de curvas agora limita o número de processos às espécies disponíveis em amostras menores que quatro.

GBA iniciou por 900 quadros. Windows e Linux passaram em seis casos cada com SHA-256 do GBA `c002fccadee587c8c9c9df38498719d15f93a213dd052e5c68ec446073f4d0a7` nos dois manifestos. A campanha completa permanece no backlog.

## Etapa 92 · Sinais de rádio

Em Goldenrod, a guia da Radio Tower 2F reproduz a gravação após a entrevista de Violet e convida a identificar o som. Em Mossdeep, o cientista do Centro Espacial 1F oferece a última mensagem do comboio ou o caminho até o navegador no estágio 16, preservando a prioridade do Aurora Ticket. As escolhas são repetíveis. Referências de cenário [Radio Tower](https://github.com/pret/pokecrystal/blob/master/maps/RadioTower2F.asm) e [Centro Espacial](https://github.com/pret/pokeemerald/blob/master/data/maps/MossdeepCity_SpaceCenter_1F/scripts.inc).

Passaram 20 testes unitários e 14 casos preparados em PT-BR no mGBA. As quatro respostas novas foram conferidas nas capturas. Ainda falta avaliar o áudio por escuta, a persistência em save real e o percurso contínuo. GBA iniciou por 900 quadros. Os seis testes nativos passaram em Windows e Linux, com SHA-256 do GBA `336b5a78a0afd4b17fa438863dbd1dff24cda3d0f690a49f4cf1a9f23d4800bc` em ambos os manifestos.

Use scripts/gallery_campaign92.py com as pastas locais output/before92, output/after92 e output/mem92. A galeria abriu no Chrome com 14 espécies e quatro diálogos. As curvas de nadadores, peixes e grandes voadores mudaram em 56 dos 112 pares de quadros. O primeiro quadro de cada espécie permaneceu igual.

## Etapa 93 · Informação durante as invasões

O guia de Goldenrod 2F permite ouvir o microfone do estúdio durante a invasão ou pedir instruções. A conversa muda com a derrota do vigia. A testemunha de Slateport explica a localização do estaleiro ou identifica o marinheiro e o montanhista nos estados 7 e 8. O revisor apontou uma ambiguidade e as duas traduções agora indicam que o montanhista fica à direita do marinheiro. Referências de cenário [Radio Tower](https://github.com/pret/pokecrystal/blob/master/maps/RadioTower4F.asm) e [Slateport](https://github.com/pret/pokeemerald/blob/master/data/maps/SlateportCity/scripts.inc).

Passaram 24 testes unitários, 22 casos preparados no mGBA em PT-BR, 900 quadros de inicialização e seis testes nativos em cada plataforma. Windows e Linux apontam para o SHA-256 do GBA `5755088d2d1db785157448cf6aaae5bd1f1d93877f8cb1c4d497ab861861693b`. O teste confere as respostas e o retorno dos controles sem mudar o estágio ou a derrota dos treinadores. Não percorre o caminho nem enfrenta os treinadores.

A galeria scripts/gallery_campaign93.py usa before93, after93 e mem93 locais em output. Chrome carregou 14 espécies e oito respostas. Os movimentos de pulsação, balanço e passos curtos alteraram 66 de 112 pares em Dewford. O primeiro quadro de cada espécie foi preservado.

## Etapa 94 · A volta da rádio e o enigma da carta

Após a retomada da rádio, a guia de Goldenrod 1F oferece notícias do lago ou informações sobre os estúdios. Após a captura ela sugere conversar com o aluno de Violet, sem antecipar a entrevista. Os diálogos do epílogo e do relógio do porto mantêm prioridade. Em Slateport o enigma relaciona cinzas e cratera nos estágios 9 e 10. A pista aponta à Rota 112 antes do pesquisador e à válvula da caverna pela Rota 128 depois. Referências de cenário [rádio](https://github.com/pret/pokecrystal/blob/master/maps/RadioTower4F.asm) e [Slateport](https://github.com/pret/pokeemerald/blob/master/data/maps/SlateportCity/scripts.inc).

Passaram 34 testes unitários, 30 cenários preparados no mGBA, 900 quadros de inicialização e seis testes nativos em cada sistema. A correção de cronologia foi recompilada. SHA-256 final do GBA confirmado nos manifestos Windows e Linux `df192fe39f71a6d298cf3f354361f386ef6c3cd08eb03d65f1fae711f6e862c5`. Os testes verificam escolhas em estados preparados, sem percorrer a campanha ou garantir persistência em save real.

A galeria scripts/gallery_campaign94.py usa before94, after94 e mem94 locais em output. O Chrome carregou 14 espécies e 16 capturas de diálogo PT-BR. A flutuação, o voo planado e as batidas de asa diferem em 66 de 112 pares. Os quadros iniciais foram preservados.

## Etapa 95 · O farol e a fornalha

O guia no segundo andar do farol de Olivine indica como chegar à casa do herborista ou levar o remédio a Ampharos. O jogador também pode observar os barcos pela luneta. O boletim conserva prioridade. O pesquisador no Monte Chimney permite ensaiar a escolha da válvula e, após o resgate, consultar a pressão ou seguir as pegadas da equipe Magma. Referências de cenário [Olivine](https://github.com/pret/pokecrystal/blob/master/maps/OlivineLighthouse6F.asm) e [Monte Chimney](https://github.com/pret/pokeemerald/blob/master/data/maps/MtChimney/scripts.inc).

Passaram 40 testes unitários e 38 casos no mGBA com estados preparados, incluindo as oito decisões novas. A resposta azul em PT-BR ocupa uma linha adicional e foi capturada até a última palavra. GBA iniciou por 900 quadros. Windows e Linux passaram nos seis casos por sistema, com SHA-256 do GBA `71a30e3aa80e89a5d57900c9de283d142ae4fdcdf4e9bbc9db20db2f68b94404`. O percurso completo e a persistência dos eventos após reiniciar permanecem pendentes.

O gerador scripts/gallery_campaign95.py usa before95, after95 e mem95 em output. A galeria abriu no Chrome com 17 espécies e 17 capturas de diálogo. Mudaram 66 de 136 pares de quadros nas curvas, sem alteração no primeiro quadro de cada espécie.

## Etapa 96 · O primeiro barco e as marés de Lilycove

Depois da cura de Ampharos, o guia de Olivine 1F oferece um bilhete da primeira tripulação que retornou ou uma descrição dos sinais luminosos. A missão do boletim mantém prioridade. Em Lilycove o pescador orienta a investigação no 1F do esconderijo Aqua ou no 4F do esconderijo Magma, de acordo com o progresso. Referências de cenário [Olivine](https://github.com/pret/pokecrystal/blob/master/maps/OlivineLighthouse6F.asm) e [Lilycove](https://github.com/pret/pokeemerald/blob/master/data/maps/LilycoveCity/scripts.inc).

Passaram 46 testes unitários, 44 cenários preparados no mGBA, 900 quadros de inicialização e seis testes nativos por sistema. A ROM local corresponde ao SHA-256 `5f129f7fe1231de19a5891d1556452f39cf5849859fb036c3a8748ed99630d01` dos manifestos Windows e Linux. A persistência em save de campanha e a travessia completa não foram testadas.

A galeria scripts/gallery_campaign96.py usa as capturas locais before96, after96 e mem96. Foram comparados 144 pares em 18 espécies com cinco variações de movimento. Houve diferença em 97 pares, mantendo as poses iniciais.

### Revisão das etapas 91 a 96

Execute `python -B scripts/gallery_night96.py` com as pastas de capturas das seis etapas em output. O Chrome abriu output/galeria91-96.html com 91 espécies distintas, 728 pares de quadros e 61 imagens de diálogos em seis capítulos. Cada espécie é comparada na etapa em que mudou. Os números não medem a conclusão de todas as animações nem o progresso geral da campanha.


## Etapa 97 · Líderes e Ligas regionais

As 16 vitórias em dupla contam como insígnias nos scripts. Juan ocupa o ginásio de Sootopolis e Wallace continua na Liga. O livro de Hoenn exige os oito líderes, o comboio e a Liga. A transmissão final de Goldenrod verifica os oito líderes de Johto. Os computadores do laboratório de Elm indicam pendências sem interromper os relatórios. O guia de Johto liga a recepção ao Planalto Índigo após Kanto, Silver e os oito líderes.

A auditoria encontrou dois acessos bloqueados por NPCs. Ambos foram liberados. Veja [geografia](GEOGRAPHY.md), [Johto](JOHTO_STORY_AUDIT.md) e [Hoenn](HOENN_STORY_AUDIT.md). As equipes são provisórias. A campanha contínua permanece na [issue 25](https://github.com/matheus013/pokemon-g-world/issues/25).

O mGBA passou em 28 cenários do registro e da transmissão, com recarga das 16 vitórias, 10 dos computadores de Elm, 14 dos relatórios e 7 da passagem para o Planalto. Os cenários usam estados preparados. A cerimônia de Johto ainda precisa de validação em jogo. A galeria local gerada por scripts/gallery_campaign97.py reúne 40 capturas.

61 testes Python passaram. A versão GBA iniciou por 900 quadros. Windows e Linux passaram em seis testes nativos cada, com manifestos vinculados ao SHA-256 GBA 8e46ae01b160328e26ed449a0f5ba1bab61fc71c8f4414cafe73ea12cbe0c4db. Esses testes não verificam as campanhas completas no PC.

### Complemento da etapa 97

Cerimônia de Johto aprovada em 13 cenários até o registro. A derrota e nova tentativa contra Falkner passaram duas vezes com reposicionamento instrumentado entre as lutas. A descida direta do terraço da Trainer Hill passou no teste de 16 portas. Galeria ampliada para 42 capturas. A build final GBA passou em 900 quadros, SHA-256 00b36ff6173194edcb1af9934dc2fe47096f52358411ce2dea4297a4f5ebedc6. Seis testes aprovados em cada plataforma nativa com o novo manifesto.

## Etapa 98 · Geografia regional

Foram registrados 100 mapas novos, 32 em Johto e 68 em Hoenn. O [catálogo](GEOGRAPHY_GITHUB.md) tem 91 referências atendidas por mapas ou variantes locais. O [teste do catálogo](../scripts/test_geography_catalog.py) confere os destinos e o tamanho dos layouts. A [auditoria de conexões](../scripts/test_region_warp_graph.py) verifica a ida e a volta no grafo. Os dois testes juntos não simulam colisões, bandeiras de história ou toda a campanha.

| Região | Mapas conectados | Saídas com destino válido | Conexões direcionais |
|---|---:|---:|---:|
| Johto | 254 | 669 | 94 |
| Hoenn | 350 | 947 | 156 |
| Total | 604 | 1.616 | 250 |

Os mapas usam recursos do próprio projeto. O porto aproveita o desenho do S.S. Anne em uma instância independente. Os andares dos Centros compartilham uma planta e preservam retornos separados. O parque integra visita e concurso. Os caminhos de maré coexistem em Shoal Cave. O acampamento troca a luz do cume e a captura do Gyarados altera a margem do lago. A passagem para Victory Road usa o 2F de Kanto. A Câmara Selada compartilha as plantas de Marine Cave, com mapas e saídas independentes.

Veja os testes de [Johto](JOHTO_TRAVERSALS.md), [Hoenn](HOENN_TRAVERSALS.md) e [serviços e navio](HOENN_GAPS.md). A etapa cobre geografia. Relógio, decoração, recompensas, encontros e o teste contínuo das três regiões têm escopos próprios.

A galeria local output/galeria98.html reúne 26 capturas em 13 pares. O gerador scripts/gallery_campaign98.py usa as capturas locais das duas versões. Os arquivos de saída ficam fora do Git.

Validação final da etapa 98. Os 39 testes Python passaram. A ROM iniciou por 900 quadros no mGBA. Os executáveis nativos passaram em seis cenários cada no Windows e no Linux com vídeo e áudio simulados, incluindo importação e recarga. Os manifestos apontam para o SHA-256 GBA 49e6159403547000d4ac582124522a6b33a2d81f1f640c0269a42a3eb0303a52. A compilação incremental usou uma base local preparada e os testes de travessia foram feitos na versão GBA.

## Etapa 99 · Notícias de duas regiões

O programa de Goldenrod encerra as investigações de Olivine, Meteor Falls, New Mauville e Câmara Selada após as duas Ligas e os relatórios regionais. Os cientistas no segundo andar dos Centros de Hoenn e no lobby de Ecruteak orientam o jogador. O Mt. Silver ganhou um recado para a rádio. A sinalização de Goldenrod deixou de indicar o piso anterior no quinto e no sexto andar. Veja [percursos, estados e interações](REGIONAL_EVENTS.md).

O mGBA confirmou a missão do navio com 204 comandos, a subida e descida do Mt. Silver com 502 comandos, 16 casos da loja, 18 percursos de serviços, 13 cenários da cerimônia de Johto, 28 do registro e da transmissão, 14 dos relatórios e 18 do retorno. Cada teste começa em um ponto preparado. O teste de campanha completa permanece na issue 25.

Passaram 91 testes Python. A ROM iniciou por 900 quadros. O SHA-256 GBA 5d93f12d2bc1fa5d2261089eafa3187775665e6ea67c5f9681f62914ab6f9bbe consta nos dois manifestos nativos. Windows e Linux passaram em 6/6 casos cada, incluindo importação e recarga de save, com áudio e vídeo simulados. A compilação incremental usou bases locais preparadas. Os testes específicos dos eventos foram no GBA. A galeria local output/galeria101.html contém 21 pares de capturas e usa scripts/gallery_events.py. ROM, saves e capturas ficam fora do Git.
