# Pokémon G World

## Meta da versão 1.0

A primeira versão completa reúne Kanto, Johto e Hoenn. Antes de lançar, concluir a história e os interiores, conferir a travessia entre regiões e testar do início ao pós-jogo em Normal e Hardcore. A revisão final de times e balanceamento fica para depois das demais funcionalidades. O número de mapas registrados mede cobertura geográfica e não atesta a conclusão da campanha.

## Depois da versão 1.0

Cada expansão principal acrescentará **uma região por vez**. A ordem ainda está aberta. A proposta é validar mapa, história, progressão, capturas, salvamento e retorno às regiões anteriores antes de começar a próxima. Correções e melhorias podem sair entre as expansões. O teto de nível ampliado continua no backlog.

## Origem do projeto

Pesquisa de 07/11/2026. Histórico passo a passo, com verificações e pendências: [MULTIREGION_WORKLOG.md](MULTIREGION_WORKLOG.md). Escopo autorizado: manter Pokémon G World e acrescentar os mapas
completos de Johto e Hoenn. A preservação anterior dos mapas deixa de ser uma restrição
à expansão. Não implica remover Kanto ou trocar a engine por Emerald.

## Fontes verificadas no GitHub

| Fonte | Evidência | Uso proposto |
|---|---|---|
| [pret/pokeemerald](https://github.com/pret/pokeemerald) | 518 arquivos `data/maps/*/map.json`; Littleroot possui 3 warps e conexão com Route101 | Fonte principal de Hoenn, incluindo layouts, tilesets e eventos originais |
| [resetes12/HNS_modern](https://github.com/resetes12/HNS_modern) | 957 arquivos de mapas; NewBarkTown possui 8 warps e conexões com Route29 e Route27; Ecruteak e interiores presentes | Candidato principal de Johto já adaptada ao GBA |
| [Marcogn/pokehns-expansion-plus](https://github.com/Marcogn/pokehns-expansion-plus) | 1499 arquivos de mapas, incluindo interiores Ecruteak com sufixo `_hns` | Alternativa mais ligada ao pokeemerald-expansion; avaliar dependências adicionais |
| [Eemeliri/soulgold](https://github.com/Eemeliri/soulgold) | 1106 arquivos de mapas, incluindo Ecruteak e interiores | Alternativa com alterações próprias de Johto |
| [HoboAstronaut/pokeemerald-definitive](https://github.com/HoboAstronaut/pokeemerald-definitive) | README descreve exteriores de Johto em desenvolvimento | Referência multirregional, não prova de Johto completa |

Contagens abrangem TODOS os mapas dos repositórios, não apenas uma região. Não
comprovam completude, qualidade nem funcionamento no Pokémon G World. Foram conferidos
metadados e exemplos de mapas, não percorridas campanhas.

Pins consultados:

- pret/pokeemerald: `731ad5bfd6e6f265508d0efcca0ba42f9dcf5881`
- resetes12/HNS_modern: `bf25b6ecd23c009b899da570d62a210f35e01809`
- Marcogn/pokehns-expansion-plus: `85b0a462262cb9e1f7e028f872859b003bda0e58`
- Eemeliri/soulgold: `3f4d90aa8f8bc50054c817d7bd59fcdfcfb4933d`

A API não informou licença SPDX para essas fontes. Antes de incorporar contribuições
de fãs, conferir as condições e créditos de cada recurso; disponibilidade pública não
significa licença irrestrita. Nenhum desses recursos foi incorporado nesta etapa.

## Ordem de implementação

### Integração e publicação

A expansão foi integrada à `main` a partir de `codex/firered-johto-hoenn`. O código inclui mapas, eventos e testes em desenvolvimento. A distribuição de uma nova versão depende da validação de novos saves, das campanhas e dos [testes de integração](TEST_CHECKLIST.md). Os testes no mGBA usam builds locais isoladas.

- Não há workflows ativos em `.github/workflows` nesta branch após a retirada
  dos workflows HeartGold. O workflow aninhado do FireRed não é executado pelo GitHub.

| Marco | Entrega verificável | Estado |
|---|---|---|
| M0 | Branch isolada, escopo e fontes fixadas | Concluído |
| M1 | Inventário técnico, classificação regional e matriz de dependências | Iniciado: inventário técnico gerado; classificação e scripts pendentes |
| M2 | Conversão piloto de New Bark/Route29 e Littleroot/Route101 | Concluído na engine: Hoenn (Littleroot, Route 101, 5 interiores; grupo 43) e Johto (New Bark, Route 29, 6 interiores; grupo 44), testados andando na ROM (build isolada), com encontros selvagens nas duas rotas e na água de New Bark e seções com nome. Faltam eventos e o resto do M5 |
| M3 | Geografia completa de Johto, incluindo interiores/cavernas | Em andamento (lote 1: Cherrygrove, Routes 30/31; lote 2: Violet City e portão da Route 31; lote 3: Route 32 e seu Centro Pokémon; lote 4: Union Cave 1F, Route 33 e Azalea Town; lote 5: Ilex Forest e Route 34; lote 6: Goldenrod City; lote 7: Routes 35 e 36, anel de Johto fechado; lote 8: Route 37 e Ecruteak; lote 9: Routes 38/39 e Olivine; lote 10: Route 42 e Mahogany; lote 11: Route 43 e Lake of Rage; lote 12: Routes 44 e 46; lote 13: Route 45 e Blackthorn; lote 14: Routes 40/41 e Cianwood; lote 15: Routes 27 e 26; lote 16: Dark Cave; lote 17: Ice Path 1F e Mt. Mortar 1F; lote 18: Tohjo Falls e Route 26 norte, seguido por Dragon’s Den e pelos subsolos de Ice Path e Union Cave, Slowpoke Well, Mt. Mortar, Whirl Islands, Safari Zone, Mt. Silver, esconderijo de Mahogany e Radio Tower) |
| M4 | Geografia completa de Hoenn, incluindo interiores/cavernas | Em andamento (lote 1: Oldale, Routes 102/103, Petalburg; lote 2: Route 104, Petalburg Woods, Rustboro; lote 3: Route 116, Rusturf Tunnel, Verdanturf; lote 4: Route 117 e Mauville; lote 5: Route 110 e Slateport; lote 6: Routes 118 e 111; lote 7: Route 109; lote 8: Route 112 e Lavaridge; lote 9: Route 113 e Fallarbor; lote 10: Routes 114 e 115; lote 11: Route 119 e Fortree; lote 12: Routes 120/121 e Lilycove; lote 13: Routes 122 e 123; lote 14: Routes 105–107 e Dewford) |
| M5 | Transporte, Fly, cura, mapa regional, IDs e save compatíveis | Parcial: SEAGALLOP pós-Liga; seções com nome; mapa regional com páginas roláveis de Hoenn/Johto (arte original), menu de troca em duas colunas e Fly para Littleroot/New Bark. save e Continuar testados em Hoenn e Johto. Pendente: demais cidades, quest log e saves antigos |
| M6 | Eventos, encontros, desafios e progressão interligados | Parcial: ambiente, personagens, resgate de Birch/May e pedido de Elm/iniciais/Silver nos pilotos; demais eventos e campanhas pendentes |
| M7 | Builds locais isoladas e percurso completo sem teleportes | Parcial: percurso contínuo dos pilotos testado na ROM (Vermilion → Hoenn → Vermilion → Johto → Vermilion só com comandos simulados, 245 operações). Pendente: o mesmo para a geografia completa e uma campanha desde o início |
| M8 | Revisão final, integração em main e publicação | Pendente |

### Evidência inicial

O script `scripts/audit_region_maps.py` gerou os inventários
[Hoenn](map-audits/hoenn-source.json) e [candidato Johto](map-audits/johto-source.json).
Verifica existência dos layouts/borders/blocos, tamanho dos blocos e resolução dos
destinos estáticos. Warps dinâmicos ficam registrados para revisão de scripts.
Resultado: 518/957 mapas inventariados, 13/100 IDs coincidentes com FireRed,
nenhum problema nesses checks limitados. Isso não comprova a compatibilidade dos
tilesets nem a ausência de erros de scripts, índices de warp ou campanha.
Um teste sintético verifica detecção de arquivos ausentes, tamanho incorreto,
destino inexistente, conflito de IDs e aceitação do sentinel MAP_DYNAMIC.

As fontes foram clonadas fora do repositório em `../map-references/`.
Nenhum mapa/asset original foi copiado para o Pokémon G World nesta etapa.

### Conversão piloto iniciada

`scripts/prepare_region_pilot.py` converte blocos/bordas para a partição de metatiles
do FireRed sem alterar colisão ou elevação. Emerald usa partição 512; FireRed e
HNS_modern usam 640. Foi executado em NewBarkTown, Route29, LittlerootTown e Route101.
Os arquivos intermediários ficam em `.build/region-pilots/` (ignorados pelo Git);
não são builds, mapas registrados na engine nem mods jogáveis.

Relatórios com hashes e dependências: [Johto piloto](map-audits/johto-pilot.json) e
[Hoenn piloto](map-audits/hoenn-pilot.json). Três testes aprovados: preservação das
64 combinações de colisão/elevação, identidade/sentinel e rejeição de dados
truncados ou IDs que excedem a partição. O conversor não deve ser executado duas
vezes sobre um resultado: lê exclusivamente o checkout fonte e exige saída nova.

Próximo passo: converter metatiles, paletas, atributos e animações dos tilesets
`Johto_General/NewBarkTown` e `General/Petalburg`. Ainda não importar scripts
diretamente: flags/variáveis e constantes pertencem a engines diferentes.

### Tilesets e interiores: avanço de 07/11

- `scripts/region_tilesets.py`: análise dos metatiles realmente usados pelos pilotos,
  paletas, tiles, callbacks de animação e comportamentos sem nome equivalente no FR.
  Conversores testados de entradas gráficas (preservam flips) e atributos 16→32 bits
  com regras explícitas; comportamentos não revisados são recusados.
- Relatórios: [Johto](map-audits/johto-tilesets.json), [Hoenn](map-audits/hoenn-tilesets.json).
  Headbutt, grama curta, portas e um tipo de salto precisam de adaptação semântica.
  Há entradas usando paleta 14 em Littleroot: investigar transparência/uso efetivo
  antes de remapear para as 13 paletas carregadas pelo FR. Não substituir por zero.
- `scripts/plan_region_import.py`: amplia o piloto pelos warps de interiores e
  propõe grupo novo com nomes prefixados, sem modificar grupos/IDs existentes.
  Plano Johto revisado: 8 mapas, 58 referências distintas a scripts e 7 links de fronteira.
  Plano Hoenn: 7 mapas, 59 scripts e 1 link de fronteira. Nenhum índice numérico
  inválido de warp identificado nesses conjuntos. Destinos via scripts não são
  descobertos automaticamente; não é prova de completude da região.
- Planos: [Johto](map-audits/johto-import-plan.json), [Hoenn](map-audits/hoenn-import-plan.json).
  Ambos partem do mesmo hash de grupos: recalcular o segundo após registrar o primeiro.
- Dez testes unitários aprovados. Sem builds, instalação de mapas ou alteração da engine.

## Backlog: progressão estendida

Nível máximo (antes 500; decisão de 08/11: 255) e nova curva de progressão ficam adiados por solicitação do usuário.
Limite atual: 100. Não ampliar campos de save, experiência, atributos ou regras de
nível durante a etapa de mapas. Reavaliar depois da integração regional.

Decisões de 08/11/2026:

- **Level cap 255:** projeto separado, feito depois na `main`, fora desta branch. Exige revisar
  `MAX_LEVEL` (26 usos em 10 arquivos), a tabela de experiência e o campo `metLevel` do save, que
  hoje guarda até 127.
- **Remaster para desktop em Godot:** depois de fechar a expansão (plano em
  [REMASTER_PLAN.md](REMASTER_PLAN.md)).
- **Rebalanceamento geral ao fechar a expansão:** os níveis da história dos pilotos (Zigzagoon 84,
  May 86–89, faixa pós-Liga) são provisórios e serão revistos junto com todo o jogo quando Johto e
  Hoenn estiverem completas.

1. Inventariar mapas de cada região: exteriores, interiores, cavernas, andares,
   áreas especiais e mapas auxiliares. Registrar inclusões e exclusões explicitamente.
2. Fazer pilotos New Bark + Route29 e Littleroot + Route101, com ao menos um interior
   e uma conexão de retorno em cada região. Primeiro validar dados; testar em GBA e PC
   na etapa final de builds locais isoladas, respeitando a política acima.
3. Importar geografia completa de Johto, depois Hoenn, por grupos de mapas com
   validação automática de destinos de warps, conexões e arquivos referenciados.
4. Integrar viagens regionais, mapa de navegação, Fly, locais de cura/respawn e saves.
5. Integrar eventos, NPCs, treinadores, encontros e progressão. Mapas caminháveis
   não equivalem a campanhas completas de Gold/Silver/Emerald.
6. Testar percurso sem teleportes, entrada/saída de interiores, Surf, mergulho onde
   adotado, bicicletas, escadas, cavernas, derrota, save/reload e retorno a Kanto.

## Adaptações obrigatórias

- Converter tilesets, paletas, metatiles, atributos de colisão e comportamentos
  Emerald para as convenções FireRed; não copiar `map.bin` isoladamente.
- Resolver IDs de mapas/layouts, grupos, regiões e limites de armazenamento.
- Traduzir constantes de música, clima, gráficos de NPCs, variáveis, flags e scripts.
- Conferir capacidade da ROM e recursos GBA; testar também a build nativa.
- Não deslocar IDs antigos sem estratégia para saves existentes.
- Definir pontos de acesso e ritmo de progressão entre regiões antes de publicar.

## Organização efetuada

Somente `games/super-fire-red` permanece em `games/`. Super Z-A (incluindo ZA-MODS.md),
Super HeartGold/SoulSilver e seus dois workflows foram movidos para
`C:/Users/mathe/Documents/ChatGPT/archived-projects-2026-11-07/`.
Não foram apagadas ROMs, saves externos nem outros worktrees. O histórico do projeto arquivado permanece acessível no Git pelo commit `789dc63c`.

### Interiores convertidos e exclusão de conteúdo doador

Os blocos/bordas dos 15 mapas do piloto (8 Johto, 7 Hoenn) foram convertidos em
área isolada. Relatórios: `map-audits/johto-interiors.json` e
`map-audits/hoenn-interiors.json`; dependências gráficas nos correspondentes
`*-interior-tilesets.json`. Não são builds nem mapas integrados à engine.

O fechamento automático por warps incluía WorldHub, uma área própria de HNS_modern.
O planejador agora aceita exclusões explícitas e rejeita exclusão de mapas iniciais.
WorldHub foi excluído; o warp que leva a ele permanece listado como fronteira
pendente, sem ser silenciosamente removido dos dados. Um teste de grafo sintético
valida essa regra. As 117 referências a scripts do piloto ainda precisam de revisão.

A análise da paleta 14 de Littleroot encontrou referências aos tiles 800–803 e
816–819 nos metatiles secundários 74/75; a imagem estática Petalburg contém 160
slots de tiles. Portanto não é seguro remapear/copiar cegamente essas entradas.
É necessário verificar como são usadas/renderizadas antes de escolher substituição.
Também foram identificadas diferenças de índices/rotinas de animação de portas.
Nenhuma dessas pendências foi declarada resolvida por teste de componente.

### Normalização estática das camadas de Littleroot

Oito quadrantes inferiores nos metatiles Petalburg 74/75 usam paleta 14 e tiles
fora da imagem estática. Cada quadrante correspondente superior tem 64 pixels
opacos (nenhum índice transparente 0). O novo `scripts/normalize_region_layers.py`
confere isso e só então substitui a entrada inferior inválida por zero, mantendo
as entradas superiores intactas. Rejeita camada diferente de NORMAL, transparência
ou tile superior inválido. Não normaliza indiscriminadamente outros mapas.

[Evidência e hashes](map-audits/hoenn-layer-normalization.json). Resultado privado:
`.build/region-pilots/hoenn-normalized/petalburg-metatiles.bin`.
Isso resolve a referência inválida para composição ESTÁTICA desses quadrantes;
não prova comportamento correto durante animações, escrita em VRAM ou efeitos.
Ainda faltam converter os tiles/paletas e integrar callbacks de portas.

Suite atual: 13 testes aprovados. A ferramenta de inspeção de pixels requer Pillow
(execução local com Pillow 13.0.0). Nenhuma build ou release gerada.

### Gráficos estáticos de Hoenn convertidos

`scripts/convert_hoenn_graphics.py` prepara General/Petalburg exclusivamente para
Littleroot/Route101: amplia a folha primária para 640 tiles, remapeia tiles
secundários de base 512 para 640 e paletas secundárias de base 6 para 7.
Preserva flips e valida os hashes da normalização de entrada.
Foram preenchidos 32 metatiles primários e 48 secundários. Comparação de 40.960
pixels (cor/transparência) antes/depois sem diferenças em relação à entrada
estática normalizada, não em relação a capturas do jogo.

Saída local: `.build/region-pilots/hoenn-static-graphics/`. Metatiles não utilizados
pelo piloto ficam zerados: o pacote NÃO serve para outras áreas, e ainda não é
instalável. Faltam atributos, animações e portas. [Relatório](map-audits/hoenn-static-graphics.json).
Suite ampliada para 15 testes, incluindo flips/transparência e padding 4bpp.

### Atributos do piloto Hoenn

`scripts/convert_hoenn_attributes.py` converte os 80 atributos usados pelos dois
exteriores para u32 do FR, com regras explícitas e rejeição de comportamentos
desconhecidos. Preserva camadas; grama alta recebe terreno de grama e encontros
terrestres; portas usam MB_WARP_DOOR; saltos sul preservam direção. MB_JUMP_SOUTHEAST
não possui predicado de movimento no fonte Emerald consultado (aparece apenas na
enumeração e tabela de flags como UNUSED), portanto o piloto o trata como terreno
normal sem criar salto diagonal. Isso exige confirmação em jogo na validação final.

[Relatório por metatile](map-audits/hoenn-attributes.json). Arquivos intermediários
em `.build/region-pilots/hoenn-attributes/`. Entradas não utilizadas ficam zeradas;
não reutilizar o pacote em outros mapas. Ainda faltam animações, portas, eventos
e registro na engine. Suite: 17 testes aprovados. Nenhuma build gerada.

### Portas de Littleroot preparadas

`scripts/prepare_hoenn_doors.py` prepara as portas das casas e laboratório:
2 imagens, 6 quadros de 16x32 pixels, 768 bytes por animação, offsets
0/256/512 compatíveis com os quadros OpenLarge/CloseLarge do FR (DOOR_SIZE_1x2).
IDs remapeados: 0x248/0x249 → 0x2C8/0x2C9; paletas remapeadas para o pacote Hoenn.
O PNG Littleroot contém índices de bancos acima de 15; o conversor reproduz
explicitamente a redução ao nibble baixo de `pokeemerald/tools/gbagfx/gfx.c`.
São 3.072 pixels indexados conferidos após encode/decode contra essa convenção.

[Relatório](map-audits/hoenn-doors.json). Arquivos e trecho C em
`.build/region-pilots/hoenn-doors/`, fora do Git. O trecho NÃO foi instalado:
a escolha da tabela precisa depender do tileset/região, porque IDs podem colidir
com portas de Kanto. Falta testar redesenho da porta fechada, animação e warps na
engine. Suite: 20 testes aprovados. Nenhuma ROM/executável compilado.

### Correções na engine antes da integração das portas

Revisão de `src/field_door.c`, comparada com a implementação pública de
[pret/pokeemerald](https://github.com/pret/pokeemerald/blob/731ad5bfd6e6f265508d0efcca0ba42f9dcf5881/src/field_door.c):

- `DrawClosedDoor` agora procura o metatile na tabela antes de escolher a altura
  do redesenho. Antes usava a primeira entrada, independentemente da porta.
- `BuildDoorTiles` usa quatro paletas por metade e as reutiliza na camada
  transparente. Antes a metade inferior lia quatro bytes além do array de oito.

`scripts/test_field_door_native.py` extrai as funções C reais, fornece stubs do
mapa e executa um pequeno teste de host com AddressSanitizer/UndefinedBehaviorSanitizer.
Valida ambas as metades com paletas distintas, porta de uma e duas células, e ID
desconhecido. Passou no Ubuntu/WSL com `cc -Wall -Wextra -Werror`; os 20 testes de
conversão de regiões também passaram. Não é uma build do jogo nem validação de
VRAM, animação, warps ou campanha. A seleção da tabela por tileset continua
pendente; os assets Hoenn continuam apenas em staging local ignorado pelo Git.

Reprodução do teste de C no Linux/WSL, na raiz do projeto:
`python3 scripts/test_field_door_native.py`.

### Seleção de portas por tileset

`field_door.c` agora seleciona a tabela pelo par exato de ponteiros dos tilesets
primário e secundário do layout atual. Os cinco pontos de entrada (abrir/fechar
sem animação, animar abertura/fechamento e som) consultam o mesmo seletor.
Isso evita mudar a estrutura binária `Tileset` ou guardar a seleção em saves.

O cadastro `src/data/door_tilesets.h` permanece vazio, com sentinela: nenhum
tileset Hoenn foi registrado antes de seus recursos existirem na engine.
Pares não registrados mantêm a tabela FireRed. Um par registrado usa somente sua
própria tabela, inclusive quando um ID está ausente; não mistura portas de Kanto.

Segundo teste C com ASan/UBSan aprovado: ID 0x2C8 presente em duas tabelas com
tamanhos e sons diferentes, ausência de ID na tabela importada, divergência
isolada de cada tileset, cadastro vazio e layout nulo. Os 20 testes de conversão
também passaram. Esses testes exercitam funções extraídas do fonte com stubs;
não compilam o jogo completo nem validam transições entre mapas em execução.
Próximo passo: instalar os recursos do piloto e cadastrar o par real de tilesets,
após resolver as animações dos tilesets e os scripts necessários.

### Animações dos dois exteriores Hoenn

`scripts/prepare_hoenn_animations.py` lê as sequências, destinos e tamanhos DMA
de `pokeemerald/src/tileset_anims.c`, confere os inicializadores e o agendamento
esperado, e cruza as faixas de tiles com o inventário do piloto. Das cinco
animações General, apenas Flower é referenciada: tiles 508–511, três quadros
de 128 bytes, sequência 0/1/0/2, atualização a cada 16 ticks. O callback
secundário Petalburg é nulo. Referência consultada:
[implementação upstream](https://github.com/pret/pokeemerald/blob/master/src/tileset_anims.c).

Arquivos locais em `.build/region-pilots/hoenn-animations/`: três `.4bpp` e um
trecho C com callbacks separados dos de Kanto. Nenhum instalado na engine.
Relatório com hashes em [hoenn-animations.json](map-audits/hoenn-animations.json).
Encode/decode preservou os pixels indexados dos três quadros. A seleção por faixa,
extração de sequência e rejeição de agendamento desconhecido têm testes;
suite de conversão agora com 23 testes aprovados. Sem validação de DMA/VRAM ou
animações em execução. O pacote serve somente aos exteriores Littleroot/Route101.

Reprodução (diretório de saída deve ser novo):
```powershell
python scripts/prepare_hoenn_animations.py --source ../map-references/pokeemerald --audit docs/map-audits/hoenn-tilesets.json --out .build/region-pilots/hoenn-animations --report docs/map-audits/hoenn-animations.json
```

### Exteriores Hoenn registrados na engine

Littleroot e Route101 estão em `gMapGroup_Hoenn` (grupo 43, mapas 0 e 1), nos tilesets
`gTileset_HoennPilotGeneral`/`gTileset_HoennPilotPetalburg`, com portas e flores do
piloto e conexão entre si. Só terreno: sem eventos, warps ou encontros. Route101 virou
mapa 1, não 6 como no plano, porque os interiores ainda não podem ser registrados.
As imagens de portas e flores instaladas estavam em branco e foram refeitas a partir
dos `.4bpp` auditados (`scripts/export_region_png.py`).

`games/super-fire-red/scripts/test_region_pilot_maps.py` (antes `test_hoenn_pilot_maps.py`) compila uma ROM de validação em
diretório temporário, sem tocar na ROM distribuída. Carrega os dois mapas e Pallet
(controle) pelo New Game e confere grupo, layout, tilesets, conexões, porta, animação
e igualdade dos recursos com o staging. Detalhes e pendências no
[diário](MULTIREGION_WORKLOG.md).

### Interiores Hoenn na engine

Casa do Brendan 1F/2F, casa da May 1F/2F e laboratório entraram como mapas 2 a 6 do
grupo 43, ligados às três portas de Littleroot. As folhas secundárias do Emerald (480 e 512
tiles) não cabem nos 384 tiles do FireRed: `scripts/convert_hoenn_interiors.py` guarda só os
tiles usados (211 e 138) e confere 111.616 pixels contra a fonte. Escadas usam `MB_CAVE_DOOR`;
a célula do quarto que só deixa passar de lado ganhou o comportamento novo
`MB_IMPASSABLE_SOUTH_AND_NORTH` (0xD2) na engine, como no Emerald. O teste da ROM agora
anda por portas, capachos e escadas nos dois sentidos. Detalhes no [diário](MULTIREGION_WORKLOG.md).

### Piloto de Johto na engine

New Bark Town, Route 29 e seis interiores (grupo 44), instalados por
`scripts/install_johto_pilot.py` a partir do HNS_modern, que já usa a partição do
FireRed: tiles, paletas, metatiles e blocos entram sem conversão; só os atributos são
convertidos por regra. Importado com créditos por decisão do usuário, pois a fonte não
tem licença: [CREDITS.md](CREDITS.md). Warps e conexões para fora do piloto foram
descartados e renumerados. O teste da ROM (21 casos) anda por todas as portas, escadas,
portão e pelas duas conexões. Detalhes no [diário](MULTIREGION_WORKLOG.md).

### Encontros selvagens dos pilotos

Route 101 (Emerald), Route 29 e água/pesca de New Bark (HNS, tabela do dia) vêm de
`hack-data/region_pilot_encounters.json` (gerado por `scripts/import_region_encounters.py`) e são
acrescentadas por `balance_encounters.py` depois da distribuição das 386 espécies, sem mudar
nenhum slot de Kanto/Sevii nem os guias. O teste da ROM inicia batalhas reais nas duas rotas.
No Hardcore, Route 29 e New Bark passaram a ser áreas separadas com as seções do M5. Detalhes no
[diário](MULTIREGION_WORKLOG.md).

### Seções de mapa dos pilotos (M5)

Hoenn usa as seções que o FireRed já reserva (IDs 0–87, os mesmos do Emerald), agora com nome
via `hoenn_name`; Johto ganhou seções no fim da lista (`JOHTO_MAPSEC_START`, IDs 197 e 198),
sem mover nenhum ID salvo. Só cabem 56 seções novas antes dos valores reservados 0xFD–0xFF,
suficiente para Johto inteira. Nome ao entrar, local de encontro e áreas do Hardcore funcionam
nos pilotos. O mapa da cidade abre em Kanto (cursor em Pallet) fora de Kanto/Sevii; antes
podia travar ou ler fora das tabelas. Mapa regional próprio, Fly e cura continuam pendentes.
Detalhes no [diário](MULTIREGION_WORKLOG.md).

### Eventos de ambiente dos pilotos (fase 1)

77 eventos em 12 mapas: placas, moradores com as falas das fontes, estantes/PCs/máquinas, a Potion
da Route 29, uma árvore de Cut e a máquina de cura do Elm (`scripts/install_pilot_events.py`).
Sprites ausentes no FireRed são importados por `scripts/import_npc_sprite.py`, redesenhados numa
das quatro paletas de moradores, como o FireRed fez com o Brendan de Ruby/Sapphire (Twin e
cientista nesta fase). Traduções revisadas em `region_pilot_ptbr.json`. O teste da ROM fala com
cada evento e confere o texto. Fases 2 (personagens principais) e 3 (história) pendentes.
Detalhes no [diário](MULTIREGION_WORKLOG.md).

### Personagens principais dos pilotos (fase 2)

Decisões do usuário: a May é filha do Birch (casa da May = família Birch, casa do Brendan =
família Norman) e só falas das fontes. Entraram Birch, a família Birch, Brendan, os Vigoroths,
Silver e a amiga da mãe de New Bark, com falas originais; as mães e o Elm aparecem em silêncio,
porque todas as falas deles dependem da história. Sprites importados de Emerald e HNS e
redesenhados nas paletas do FireRed. O teste da ROM tem 119 casos. Detalhes no
[diário](MULTIREGION_WORKLOG.md).

### Acesso pelo SEAGALLOP

Depois da primeira Liga, um marinheiro no píer de Vermilion leva a Littleroot e a New Bark pela balsa
SEAGALLOP do próprio FireRed (dois destinos novos), e marinheiros nas duas cidades trazem de volta.
Antes da Liga ele não aparece. Detalhes no [diário](MULTIREGION_WORKLOG.md).

### História de Hoenn (fase 3, passo 2)

Resgate do Birch na Route 101 com o inicial da bolsa (Treecko, Torchic ou Mudkip) e batalha contra o
Zigzagoon; o laboratório e a assistente mudam conforme a história; a May batalha no quarto dela com o
time do Emerald (Lilycove) que vence o inicial escolhido, em nível pós-Liga. Detalhes no
[diário](MULTIREGION_WORKLOG.md).

## Revisão de 08/11: Elm e Silver

Pedido reduzido do Elm, escolha única entre os três iniciais, tratamento de PC
cheio e batalha de Silver integrados. May e Silver agora usam duplas e o treino
IV/EV dos desafios. Passaram 162 casos instrumentados na ROM, 28 testes Python e
2 testes nativos de portas. Esse conjunto posiciona cada cenário separadamente;
a travessia contínua e as campanhas completas permanecem pendentes.
Detalhes e limites: [diário](MULTIREGION_WORKLOG.md).
Equipes e sequência: [desafios dos pilotos](REGION_PILOT_CHALLENGES.md).

### Mapa regional e Fly (M5, passos 1 a 4)

O mapa do FireRed ganhou páginas de Hoenn e Johto com a arte original do Emerald e do HNS. As páginas
rolam para os lados e abrem na região do jogador. Hoenn e Johto entram no menu de troca, que passa a
ter duas colunas depois que uma dessas regiões é visitada. O Fly pousa em Littleroot e New Bark e,
como em Kanto e Sevii, só voa dentro da região onde o jogador está. Detalhes no
[diário](MULTIREGION_WORKLOG.md).


## Retomada de 15/11: lote de Dewford

O lote 13 está concluído (1.447 casos). O lote 14 recebido em alterações locais
acrescenta Dewford, seu Centro Pokémon e Routes 105/106/107: 135 mapas registrados
na expansão. Validação concluída: 1.469 casos e 277 batalhas de rota passaram,
com execução isolada em oito processos (aproximadamente 8min40s).

Validação adicional de 15/11: ativação de Surf por comandos, desembarque em Dewford
e seis conexões marítimas nos dois sentidos passaram. As conversas de 31 objetos
aquáticos e 30 batalhas de nadadores foram incluídas; 1.537 casos e 307 batalhas de
rota passaram. Falta a viagem contínua completa pelo mar e a batalha da Beth de Johto.
O rebalanceamento de todos os treinadores para duplas também segue pendente: os
lotes geográficos ainda preservam o formato simples/duplo dos times da fonte.

## Resultado do lote 15 de Hoenn em 17/11/2026

A Route 108 conecta as Routes 107 e 109. A expansão soma 62 mapas de Hoenn
e 74 de Johto. Passaram 1.552/1.552 cenários da ROM isolada, 39 testes Python
e 2 testes nativos de portas. Os nove casos de Surf incluem oito fronteiras
nos dois sentidos. O percurso contínuo de 245 operações cobre os pilotos.
A viagem completa pela costa e as campanhas ainda precisam de validação.
O navio permanece fechado. A batalha de Beth em Johto segue fora da suíte.

Resultados locais em `games/super-fire-red/output/tests/region-batch15.log`
e `games/super-fire-red/output/tests/region-pilot-maps/results.json`.

## Mapas e geografia em prioridade

| Região | Mapas registrados | Evidência atual | Próxima verificação |
|---|---:|---|---|
| Johto | 222 | 94 conexões direcionadas e 594 saídas. Trainer Hill na Rota 40. Trio da Burned Tower, Ho-Oh e Lugia. [Invasão e confrontos](map-audits/region-interiors.md#invasão-e-confrontos). [Missões e fazenda](map-audits/region-interiors.md#missões-e-fazenda). [Safari, Mt. Silver e Equipe Rocket](map-audits/region-interiors.md#safari-mt-silver-e-equipe-rocket) com percursos de ida e volta. [Cavernas e ilhas](map-audits/region-interiors.md#cavernas-e-ilhas) com quatro acessos pela Rota 41. [Ruínas de Alph e torres](map-audits/region-interiors.md#ruínas-de-alph-e-torres-de-ecruteak) validadas por percursos locais. [Rotas 28, 47 e 48](JOHTO_ROUTES.md) em dois percursos de ida e volta com 538 comandos. | Repetir [New Bark a Violet](JOHTO_JOURNEY.md) com encontros ativos. |
| Hoenn | 282 | 128 conexões de borda, 12 de mergulho e 822 saídas. Sky Pillar, Latios, Latias e as três ruínas dos Regis. Jagged Pass, os dois esconderijos, Groudon e Kyogre. [Teleférico e válvulas](map-audits/region-interiors.md#lago-teleférico-e-válvulas). [Liga de Hoenn](map-audits/hoenn-league.md) com cinco batalhas em dupla. [Sootopolis via Rota 126](map-audits/hoenn-underwater.md) validada no mGBA. [Lilycove a 125 via Mossdeep](map-audits/hoenn-east-coast.md) em 266 movimentos de ida e volta. | Testar as correntes até Slateport e incluir combates na [costa oeste](map-audits/hoenn-west-coast.md). |

Os 504 mapas incluem interiores. As 57 rotas numeradas do escopo estão registradas
(26–48 e 101–134). Essa contagem não mede a conclusão da campanha.
A análise da costa oeste encontrou um caminho de 210 movimentos por sentido
entre a Rota 104 e o Centro de Dewford. Os testes de geometria não simulam
a movimentação dos treinadores. Não abrir passagens diretas pelas montanhas
entre 112 e 113 ou entre 114 e 115 apenas porque os mapas são vizinhos.
A conexão entre a Rota 116 e Verdanturf passa pelo Rusturf Tunnel.

O mGBA confirmou 17 divisas marítimas em ambos os sentidos, cada uma
com início preparado e Surf ativo. Execute games/super-fire-red/scripts/test_sea_routes.py
apenas em uma cópia descartável compilada, pois ele instrumenta o código.
Falta percorrer as correntes até Slateport em uma sessão contínua.
As novas áreas ainda precisam de encontros, treinadores e eventos.
Os Centros Pokémon de Sootopolis, Ever Grande, Mossdeep e Pacifidlog e as lojas
de Sootopolis e Mossdeep abriram. O teste test_hoenn_services.py validou as seis
portas de ida e volta em sessões independentes. Os testes estáticos verificam
a enfermeira, o ponto de retorno e a marcação de visita. O mGBA confirmou as
[compras](map-audits/hoenn-mart-purchases.md) nos dois modos e a
[cura](map-audits/hoenn-nurses.md) nos quatro centros. Faltam os testes
de derrota, Fly, limite de cura no Hardcore e saída pela opção SEE YA.

### Centro Espacial, ginásios e outros interiores

O Centro Espacial de Mossdeep tem dois andares. No mGBA, o teste
test_hoenn_space_center.py entrou pela rua, visitou os dois andares e
voltou por outra parte da porta em 49 comandos. As auditorias do
[primeiro andar](map-audits/hoenn-space-center-1F-pixels.json) e do
[segundo andar](map-audits/hoenn-space-center-2F-pixels.json) cobrem 320
células. Faltam personagens e eventos da história.

O teste test_eastern_gyms.py passou em nove cenários independentes.
Em Mossdeep houve ida e volta da rua até o espaço dos líderes em 62
comandos. Os testes também cobriram os seis pares de portais. Falta a
rotação dos treinadores. Em Sootopolis, o percurso de 77 comandos passou
pelos 64 blocos de gelo e abriu as três escadas. Repetir uma placa rachada
provocou queda. O retorno do subsolo foi verificado em sessão separada.
Os líderes, as batalhas e as insígnias desses ginásios estão pendentes.

Os 52 interiores de um andar incluem residências, o salão de Dewford,
a loja de decorações de Fortree e o fã-clube de Lilycove. Há moradores em 48 dessas casas e serviços nas outras quatro. O teste test_hoenn_houses.py
validou 104 idas e voltas no mGBA, com início preparado diante de cada
porta e dois lados de saída. A opção --baseline captura apenas o exterior.
Execute os scripts de games/super-fire-red/scripts em cópias compiladas
descartáveis independentes. Os percursos começam em posições preparadas.

No mGBA, test_cave_of_origin.py percorreu os três mapas desde Sootopolis até
B1F e voltou em 118 comandos. O teste test_sky_pillar.py partiu de Surf na
Rota 131, passou por duas quedas no quarto andar, chegou ao topo e retornou
em 298 comandos. Os testes usam início preparado e Repel. O [relatório de
pixels](map-audits/hoenn-sky-pillar-pixels.json) inclui a nova praia.
Faltam os encontros de história e a mecânica da bicicleta Mach.

O grupo 43 permanece com 125 mapas e o grupo 45 tem 121 interiores.
Os índices anteriores foram preservados. Não houve carregamento de save
antigo. O script scripts/install_hoenn_houses.py converte 22 layouts com
324 tiles secundários da referência local. A reinstalação dos lotes em
cópia temporária preservou as portas e os índices de retorno.

O [combate em tempo real](REALTIME_COMBAT.md), a revisão dos times e o
balanceamento estão no backlog. O combate atual permanece em uso.

### Ever Grande e Victory Road

No mGBA, o teste test_ever_grande.py com --victory-road percorreu 282 comandos
da água em (20, 69) até a saída norte em (18, 28), com 16 capturas. Subiu a
cachoeira, desembarcou e cruzou 1F, B1F e B2F com Surf e Waterfall. Apenas a
partida é preparada. O teste usa Repel, treinadores marcados como vencidos,
Surf aprendido, insígnias 5 e 7 e HM07 na mochila. Não mede a dificuldade
da campanha. Use uma cópia compilada descartável nova por execução.

Sem argumentos opcionais, o teste sobe e desce a cachoeira de Ever Grande.
Foram verificados os bloqueios sem a insígnia, sem HM07 e sem Pokémon
compatível. O golpe aprendido funciona sem a HM. A consulta do golpe para
uso em campo também considera a HM07 na mochila em outras regiões.
O teste test_victory_road.py cobre as duas portas e sete pares de escadas
em nove sessões independentes. Reinstalar o lote 18 preserva as portas.

```sh
python -B -m unittest scripts.test_johto_connectivity scripts.test_johto_routes scripts.test_hoenn_east_coast scripts.test_hoenn_connectivity scripts.test_hoenn_west_coast scripts.test_region_coast scripts.test_coast_encounters
```

## Travessia contínua aprovada no mGBA

[Ida e volta entre Dewford e Slateport](DEWFORD_SLATEPORT.md) a partir
de uma posição inicial preparada. A corrida de controle passou com 506
movimentos e Repel. A corrida com encontros ativos passou com 514 movimentos,
9 batalhas de treinador e 13 selvagens. O teste usa uma equipe de nível 100
e não mede o equilíbrio da campanha. Veja a [revisão visual](QUALIDADE_VISUAL.md).


## Ginásios e prédios públicos de Hoenn

Os oito ginásios têm interiores. Os seis desta etapa incluem dois andares em Lavaridge. No mGBA, test_early_gyms.py e test_western_gyms.py percorreram a entrada, a posição prevista para o líder e a saída em Rustboro, Dewford, Mauville, Petalburg, Fortree e Lavaridge. Os quatro interruptores de Mauville foram acionados. Faltam a escuridão de Dewford, as barreiras giratórias de Fortree, os efeitos de vapor e os bloqueios por batalha. Treinadores, líderes e balanceamento permanecem pendentes.

A Devon tem três pisos. Os museus de Slateport e Lilycove têm dois cada. A loja de Lilycove tem cinco andares e terraço. O teste test_hoenn_landmarks.py passou em sete portas externas e nove pares de escadas com retorno no mGBA. Cada teste começa diante da passagem. A [auditoria dos interiores](map-audits/region-interiors.md) cobre compras nos dez balcões e os novos serviços da Devon. Falta a história da empresa e o sistema de decorações. O painel do elevador atende do primeiro ao quinto andar. test_lilycove_lift.py validou no mGBA os cinco destinos e o cancelamento com B, incluindo a retomada do movimento. O terraço continua acessível pela escada.

Os instaladores de 15 lotes externos preservaram a ordem das passagens. A [revisão de design](GAME_DESIGN_REVIEW.md) registra riscos das novas regiões, incluindo a cota de curas no Hardcore.

## Interiores, serviços e orientação

Os museus de Slateport e Lilycove oferecem 34 interações em 62 pontos com 33 textos distintos. O mGBA validou um ponto de cada interação em inglês e PT-BR, incluindo as instruções de mergulho. Os 27 Centros das duas regiões têm um cientista que abre o editor de atributos. Os testes de cada Centro começaram no próprio interior.

O porto de Vermilion mostra os dois destinos após a Liga. Na Rota 30, a casa do Sr. Pokémon oferece uma avaliação de amizade e um diário de viagem. A bolsa de Birch avisa sobre o PC e o combate antes da escolha. O guia do Sky Pillar registra a chegada. O percurso de Surf desde a Rota 131, subida e volta passou com 298 comandos e 23 capturas no mGBA. O [relatório de design](GAME_DESIGN_REVIEW.md) detalha cobertura e pendências.

## Capacidade para os próximos interiores

O save usa três campos de oito bits com sinal em `struct WarpData`.
Os números de mapa utilizáveis vão de 0 a 126. O motor interpreta o número 127 como MAP_DYNAMIC e pode enviar o jogador ao destino errado, como ocorreu na primeira escada da base Magma. O teste `scripts/test_region_warp_graph.py`
rejeita o primeiro índice fora da faixa. O grupo 46 recebeu a segunda sala dos sábios de
Ecruteak, o salão de jogos e a estação de Goldenrod e os oito ginásios. Os instaladores usam
`scripts/region_groups.py` para criar um grupo ao fim de `group_order`
quando os 127 IDs de um grupo se esgotam. Os mapas existentes mantêm
seus números. O teste sintético registra 255 mapas e confere as duas
mudanças de grupo, a reinstalação e a recusa quando faltam IDs de grupo.

| Grupo | Mapas usados | Posições restantes |
|---|---:|---:|
| 43 · Hoenn | 126 | 1 |
| 44 · Johto | 127 | 0 |
| 45 · Interiores de Hoenn | 127 | 0 |
| 46 · Interiores de Johto | 95 | 32 |
| 47 · Interiores de Hoenn 2 | 29 | 98 |

### Memória e restauração da tela

| Medida do linker | Antes | Depois |
|---|---:|---:|
| EWRAM estática | 261.104 B | 249.652 B |
| Folga de EWRAM estática | 1.040 B | 12.492 B |
| IWRAM | 29.824 B | 29.824 B |

A Ajuda pede 16 KiB temporários ao heap. Quando não há um bloco contíguo,
ela emite o som de erro e não abre. A tela de recuperação de gravação
usa uma reserva própria e reutiliza parte do buffer de descompressão.
A folga estática não representa o espaço livre no heap durante a batalha.

`test_overlay_memory.py` verificou a restauração dos dados gráficos e o
retorno do controle em quatro situações, com e sem pressão sobre o heap.
As seis capturas de referência permaneceram idênticas. O teste aciona a
tela de erro por software. Falhas físicas da memória flash não foram testadas.
`test_interior_save.py` completou seis gravações e seis retomadas após a mudança.
Veja os percursos na [auditoria de interiores](map-audits/region-interiors.md).
