# Interiores de Johto e Hoenn

Cada percurso usa uma cÃ³pia descartÃ¡vel da compilaÃ§Ã£o de GBA no mGBA.
Os testes preparam a posiÃ§Ã£o inicial, o idioma, a equipe e o inventÃ¡rio.
Quando o ponto de partida Ã© a rua, o teste atravessa portas e escadas
pelos controles do jogo. A validaÃ§Ã£o de saves antigos cobre um caso em
Goldenrod. A campanha completa continua sem validaÃ§Ã£o.

## Cavernas de Johto

Os trÃªs percursos comeÃ§am em um ponto externo preparado pelo teste. O mGBA
recebe comandos de movimento e de Surf, com repelente e treinadores inativos.

| Teste | Percurso de ida e volta | Limites |
|---|---|---|
| `test_dragons_den.py` | 230 comandos do ginÃ¡sio de Blackthorn ao santuÃ¡rio, com quatro usos de Surf. | A entrada, a caverna e o santuÃ¡rio usam o marcador de Blackthorn. Sem evento do anciÃ£o. |
| `test_ice_path.py` | 378 comandos entre a Rota 44 e Blackthorn pelos cinco mapas. | A queda virou escada bidirecional, o piso rachado permanece estÃ¡vel e uma rocha jÃ¡ estÃ¡ posicionada no B2F. |
| `test_union_cave.py` | 268 comandos da Rota 33 atÃ© o lago no B2F, incluindo trÃªs pares de escadas. | As duas passagens para Alph tÃªm teste prÃ³prio com Surf. |

O teste `test_johto_cave_save.py` grava em terra firme no santuÃ¡rio de
Dragonâ€™s Den, no B4F de Ice Path e no B2F de Union Cave. Em cada caso,
o mGBA reinicia, lÃª o save e o personagem alcanÃ§a a saÃ­da por comandos
do jogo. O teste nÃ£o cobre gravaÃ§Ã£o durante o Surf.

ApÃ³s o piloto de Johto, aplique `scripts/install_dragons_den.py`,
`scripts/install_ice_path.py` e `scripts/install_union_cave.py` nessa ordem,
a partir da raiz. A repetiÃ§Ã£o dos trÃªs instaladores nÃ£o alterou arquivos.
Os novos andares cobrem a geografia. Ainda faltam eventos e encontros.

## Safari, Mt. Silver e Equipe Rocket

O lote acrescenta 21 mapas, 36 saÃ­das e 20 conexÃµes direcionadas. Os testes de percurso no mGBA usaram partidas preparadas e comandos de movimento. Cada linha representa uma ida e volta independente.

| Script em games/super-fire-red/scripts | Trajeto | Comandos |
| --- | --- | ---: |
| test_johto_safari.py | Rota 48, portÃ£o, recepÃ§Ã£o, pÃ¡tio e seis habitats | 388 |
| test_silver.py | Rota 28, exterior, trÃªs pisos e cume com neve | 386 |
| test_rocket_radio.py | Rua de Mahogany, loja e seis pares de escadas pelos trÃªs subsolos | 318 |
| test_rocket_radio.py | Goldenrod atÃ© o estÃºdio oeste do quinto andar | 86 |
| test_rocket_radio.py | Goldenrod atÃ© o estÃºdio leste do quinto andar | 78 |

O caminho do Mt. Silver dispensa Rock Climb. Red e os eventos e batalhas da Equipe Rocket continuam pendentes. O quiz da torre passou em seis casos em portuguÃªs.

### Centros, salas laterais e captura

Mais dois mapas abrem os Centros do portÃ£o da Safari e do Mt. Silver. O mGBA confirmou cura, recuperaÃ§Ã£o de PP e retorno ao exterior. O editor abriu e fechou nos 27 Centros da expansÃ£o. O teste de treinamento cobriu os 46 contadores de trÃªs usos do Hardcore, inclusive apÃ³s reiniciar.

Em Mt. Silver, a elevaÃ§Ã£o da margem entre as cachoeiras impedia o Surf. O teste `test_silver_rooms.py` percorreu as duas salas laterais e voltou Ã  Rota 28 em 383 comandos com Surf, HM07 e a insÃ­gnia necessÃ¡ria. A mudanÃ§a corrige a circulaÃ§Ã£o. Itens e encontros prÃ³prios dessas salas continuam pendentes.

A entrada da Safari de Johto Ã© gratuita e automÃ¡tica ao entrar no primeiro habitat. A visita comeÃ§a com 30 bolas e 600 passos. Os seis habitats tÃªm tabelas terrestres. TrÃªs tÃªm Ã¡gua utilizÃ¡vel. A tabela aquÃ¡tica de Top Mid nÃ£o tem Ã¡gua acessÃ­vel. O teste `test_johto_safari_capture.py` registrou um Magnemite de nÃ­vel 23 na grama de Low Mid, duas bolas gastas e a entrada na equipe. Ainda falta testar capturas nos outros cinco habitats, Surf, pesca e envio ao PC com equipe cheia.

O percurso de 388 comandos sem encontros verificou a reduÃ§Ã£o dos passos sem reposiÃ§Ã£o ao trocar de Ã¡rea e a limpeza dos contadores ao sair. `test_safari_exit.py` acionou o script de saÃ­da e simulou a Ãºltima bola sem captura. Nos dois casos o jogador pÃ´de andar no pÃ¡tio de Johto. O fim por tempo e a captura na Ãºltima bola nÃ£o foram reproduzidos em batalha.

O perfil `--greetings` de `test_starter_motion.py` cobre nove saudaÃ§Ãµes e seis saltos duplos. Os 66 casos incluem controle, interrupÃ§Ãµes, direÃ§Ã£o lateral e Surf.

O Ãºnico mapa jÃ¡ registrado que mudou de layout em relaÃ§Ã£o a c047792d foi a loja de Mahogany. O teste `test_mahogany_save.py` reproduz o piso e a Ã¡rea visÃ­vel salvos na versÃ£o anterior e compara com um save atual. ApÃ³s reiniciar, ambos permitem descer ao esconderijo e voltar Ã  rua. A migraÃ§Ã£o descarta a cÃ³pia antiga do piso apenas nessa loja. A leitura da Ã¡rea visÃ­vel agora respeita o limite do vetor em todo o jogo. ApÃ³s a correÃ§Ã£o, os testes de retomada tambÃ©m passaram em Slowpoke Well, Mt. Mortar, Rota 41 durante o Surf, Dragonâ€™s Den, Ice Path e Union Cave.

O teste `scripts/test_region_warp_graph.py` verifica caminhos de ida e volta entre as cidades iniciais e os mapas registrados, incluindo quedas por script em Alph. Essa anÃ¡lise nÃ£o verifica colisÃµes nem requisitos de histÃ³ria.

O perfil `--caves` de `test_starter_motion.py` cobre 15 acompanhantes em duas animaÃ§Ãµes de espera. Passaram 66 casos com controle, interrupÃ§Ãµes, mudanÃ§as de direÃ§Ã£o e Surf.

## Cavernas e ilhas

O lote acrescenta 11 mapas e 54 saÃ­das. Os scripts em `games/super-fire-red/scripts` passaram no mGBA em percursos separados com posiÃ§Ã£o inicial preparada, HMs, repelente e treinadores jÃ¡ vencidos.

| Teste | Percurso verificado | Comandos |
| --- | --- | ---: |
| test_slowpoke_well.py | Centro de Azalea atÃ© a margem oposta de B2F e volta, com Surf nos dois pisos | 300 |
| test_mortar.py | Rota 42, 1F sul, B1F, 1F norte, 2F e retorno pela cachoeira | 335 |
| test_mortar_falls.py | Subida com HM07 e insÃ­gnia 7, seguida de descida | 82 |
| test_whirl.py --city | Centro de Cianwood, quatro entradas da Rota 41 e retorno ao Centro | 424 |
| test_whirl_deep.py | Praia sudeste atÃ© a cÃ¢mara de Lugia e volta pela mesma entrada | 598 |

`test_johto_island_save.py` gravou e recarregou em Slowpoke Well B2F, Mt. Mortar 2F e durante o Surf na Rota 41. Cada ponto teve uma etapa de gravaÃ§Ã£o e uma de retomada apÃ³s reiniciar.

Os testes cobrem circulaÃ§Ã£o. Faltam rotas alternativas entre escadas, eventos de histÃ³ria, NPCs, itens, encontros e a batalha de Lugia. A campanha completa segue sem validaÃ§Ã£o.

Os acompanhantes receberam 14 animaÃ§Ãµes de nado e 13 de pulsaÃ§Ã£o suave com duas poses. Os 64 casos de movimento no mGBA incluem curvas, interrupÃ§Ãµes e Surf na Rota 107.

## RuÃ­nas de Alph e torres de Ecruteak

| Teste no mGBA | Percurso | Limite |
|---|---|---|
| `test_alph.py` | PortÃµes das rotas 32 e 36, laboratÃ³rio, subsolo e dois acessos de Union Cave. | Os marcadores usam as rotas vizinhas. |
| `test_alph_surf.py` | 236 comandos da Rota 33 atÃ© as duas clareiras via Union Cave e de volta com Surf. | Repelente e treinadores inativos. |
| `test_alph_chambers.py` | Quatro percursos pelas salas de inscriÃ§Ãµes atÃ© o subsolo e quatro retornos pela porta de entrada. | As portas internas ficam abertas. Faltam os quebra-cabeÃ§as, recompensas e encontros. |
| `test_burned_tower.py` | 175 comandos do ginÃ¡sio Ã  queda no piso central e de volta pela escada lateral. | O buraco fica aberto antes dos eventos de histÃ³ria. |
| `test_bell_tower.py` | 493 comandos da rua atÃ© o telhado e de volta pelas salas dos sÃ¡bios, Bellchime Trail e nove andares. | Telhado diurno, sem eventos de histÃ³ria. A entrada fica no anexo dos sÃ¡bios. |
| `test_johto_tower_save.py` | GravaÃ§Ã£o, reinicializaÃ§Ã£o, leitura da memÃ³ria flash e saÃ­da no B1F da Burned Tower, no 8F da Bell Tower e na quarta sala de inscriÃ§Ãµes. | Um ponto por local. |

Os instaladores `scripts/install_burned_tower.py`, `scripts/install_alph.py` e
`scripts/install_bell_tower.py` reutilizam o registro de mapas versionado.
Reaplicar os trÃªs na Ã¡rvore atual preserva os Ã­ndices. Ao regenerar Union Cave,
reaplique o instalador de Alph para reconectar as duas saÃ­das. A contagem
de saÃ­das usa os registros de mapa e exclui quedas acionadas por script.

## Pontos de interesse

| Local | O que foi verificado | Limite |
|---|---|---|
| GinÃ¡sios de Johto | `test_johto_gyms.py` verifica as oito entradas e saÃ­das e percorre o corredor central de Olivine atÃ© o pedestal. HÃ¡ testes dos outros sete percursos. | Sem batalhas de lÃ­deres. Os percursos comeÃ§am na rua de cada ginÃ¡sio. |
| Violet | `test_johto_switches.py` testa duas passarelas e as colisÃµes em 74 comandos de ida e volta. | Usa interruptores de piso, sem elevador vertical. |
| Cianwood | TrÃªs interruptores abrem a subida em sequÃªncia. O percurso de 88 comandos verifica a passagem em cada etapa. | Sem animaÃ§Ã£o de cachoeira. |
| Mahogany | `test_mahogany_ice.py` percorre os dois campos de gelo em 43 comandos. A anÃ¡lise estÃ¡tica encontrou saÃ­da nos 121 pontos de parada alcanÃ§Ã¡veis. | A rocha em (17, 23) faz o papel do treinador ausente. Rever ao incluir os treinadores. |
| Goldenrod | `test_goldenrod_gym.py` testa as duas ordens dos interruptores e a colisÃ£o com os bloqueios ainda fechados. A guia explica o objetivo em inglÃªs e PT-BR. | Os dois interruptores sÃ£o uma adaptaÃ§Ã£o local do labirinto. |
| Saves de ginÃ¡sio | `test_johto_gym_save.py` grava, reinicia o mGBA, carrega e volta Ã  rua em Violet, Cianwood, Goldenrod e Mahogany. | Um ponto de gravaÃ§Ã£o por ginÃ¡sio, incluindo o primeiro interruptor de Goldenrod e a passarela de Violet. |
| Azalea | `test_johto_platforms.py` cobre o percurso da rua ao pedestal e de volta em 48 comandos e verifica seis pares de paradas nos dois sentidos. | Os trilhos seguem trajetos fixos. |
| Blackthorn | 172 comandos da rua ao pedestal e de volta. `test_blackthorn_save.py` salva na quarta ponte, reinicia o mGBA, carrega e volta Ã  rua. | Quatro pontes se estendem em sequÃªncia. Sem rotaÃ§Ã£o de tabuleiro. |
| Ecruteak | `test_ecruteak_ridge.py` valida uma queda, a recuperaÃ§Ã£o e o trajeto atÃ© o pedestal e de volta. A camada escura fica atrÃ¡s do jogador. | 102 posiÃ§Ãµes de queda configuradas. O teste exercita uma delas. |
| Trem Goldenrodâ€“Saffron | `test_goldenrod_station.py` verifica ida e volta, cancelamentos e diÃ¡logos em EN e PT-BR. Para embarcar no portÃ£o norte de Saffron Ã© preciso vencer a Liga e visitar Goldenrod antes. Ambos os bloqueios foram testados. | A viagem gratuita usa efeitos sonoros e escurecimento da tela. Kanto usa o portÃ£o da Rota 5. |
| Granite Cave | `test_granite_cave.py` percorre os quatro mapas em 350 comandos da Rota 106 Ã  sala de Steven e de volta, com 13 capturas. | Sem encontros no teste, evento de Steven ou piso quebrÃ¡vel. Escadas opcionais fora do percurso ainda precisam de testes. |
| Devon em Rustboro | Cinco funcionÃ¡rios nos trÃªs andares. Quatro percursos desde a rua com 509 e 510 EVs nos dois idiomas. A segunda conversa nÃ£o entrega a fita novamente. | Sem recarregar o save. A missÃ£o de entregas ainda falta. |
| Casa do Sr. PokÃ©mon | Oito visitas desde a Rota 30. Placa, diÃ¡rio e quatro faixas de amizade nos dois idiomas. | Sem missÃ£o do ovo. |
| Loja de Lilycove | Dez balcÃµes, diretÃ³rio, elevador e duas mÃ¡quinas de bebidas. 236 compras com retorno Ã  rua. Cada idioma cobriu as 54 posiÃ§Ãµes da lista nos dois modos e dez ofertas adicionais de Rare Candy no Hardcore. | O quinto andar vende doze tipos de papel de carta. As bases secretas e decoraÃ§Ãµes estÃ£o pendentes. |
| Lavaridge | Passagem da rua pelo Centro atÃ© as Ã¡guas termais e volta. Loja de ervas com Rare Candy no Hardcore. | O banho nÃ£o restaura HP. |
| Slateport e Lilycove | Sete cenÃ¡rios em cada idioma com balsa gratuita apÃ³s a Liga, cancelamento, bloqueio e visita ao motel. Cinco regressÃµes da balsa de Vermilion. | O motel nÃ£o cura a equipe. As ilhas Sevii nÃ£o foram verificadas individualmente. |
| Rota 119 | Casa e dois andares do Instituto do Clima. Consulta com e sem Surf. Compras das TMs 18, 11, 07 e 37. | Sem evento de Castform. |
| Rotas 104, 114, 116, 123 e 124 | Sete interiores e quinze casos por idioma. Duas lojas, PC de Lanette e troca de quatro cores de fragmentos por pedras. Inclui mochila cheia e recusa da primeira cor. | Sem navegar com Briney. A passagem do pesquisador estÃ¡ bloqueada. |
| Goldenrod e Olivine | Troca de vale por bicicleta, cafÃ© e PC de Bill. 28 percursos com recusa, bloqueio, conversa e terminal. | O teste do PC verifica abertura e fechamento. Falta mover PokÃ©mon entre caixas. |
| Violet, Goldenrod e Olivine | Torre Bellsprout, Torre de RÃ¡dio e Farol com trÃªs pisos cada. Doze subidas e descidas com duas respostas possÃ­veis no topo. | VersÃµes compactas, sem batalhas nem recompensas. |
| Azalea, Violet e Goldenrod | 48 casos na escola, na casa de Kurt e na floricultura. | Kurt vende cinco bolas. NÃ£o fabrica bolas de Apricorn. |

## Compras, deslocamento e persistÃªncia

- Lilycove passou por mais 20 casos com saldo insuficiente, mochila cheia,
  cancelamento e duas compras seguidas no mesmo atendimento. A correÃ§Ã£o de
  quantidade usa 32 bits atÃ© aplicar o teto de 99. Com $65.536 no Hardcore,
  a seta para baixo agora seleciona 99 Rare Candies por $99. Seis casos
  especÃ­ficos verificaram o cÃ¡lculo, inclusive uma compra de TM no Normal.
- A loja de Goldenrod manteve a entrada original e ganhou quatro pisos e
  elevador. O mGBA passou por 83 cenÃ¡rios em inglÃªs e 14 em portuguÃªs.
  A cobertura de todos os 37 itens se restringe Ã  bateria em inglÃªs.
- As duas entradas do subterrÃ¢neo de Goldenrod passaram por 30 travessias,
  com sete faixas de amizade e quatro ervas em cada modo. O Teatro de
  Ecruteak e a Casa dos SÃ¡bios tiveram dez visitas nos dois idiomas.
- A ciclovia da Rota 110 passou por 700 passos divididos em quatro viagens,
  duas a pÃ© e duas de bicicleta, sem reposicionamento durante o percurso.
  Os encontros estavam desativados. Em Cerulean e Mauville, 28 casos
  verificaram o vale. A correÃ§Ã£o evita perdÃª-lo com a mochila cheia,
  mas nÃ£o restitui vales de saves jÃ¡ afetados.
- O salÃ£o de concursos de Lilycove permite visita e avaliaÃ§Ã£o de amizade.
  A competiÃ§Ã£o e a missÃ£o da Equipe Rocket em Goldenrod seguem pendentes.
- O teste de persistÃªncia fez seis gravaÃ§Ãµes e seis retomadas apÃ³s reset.
  Chamou a rotina de save diretamente apÃ³s gravar o estado do mapa, sem
  usar o menu. Validou modo, idioma, posiÃ§Ã£o, saÃ­da, fita na Devon e
  saldo e papel de carta no quinto piso de Lilycove. O terceiro local
  foi a casa do Sr. PokÃ©mon. NÃ£o usou saves pessoais.
- O teste de compatibilidade gerou um save de 128 KiB na loja antiga de
  Goldenrod. O novo jogo o carregou com a planta anterior. Ao sair e
  entrar, apareceram a escada e a atendente. O teste alcanÃ§ou o segundo
  piso e retornou Ã  rua. Comparados a `d0dae22f`, os Ã­ndices dos mapas,
  as saÃ­das anteriores e os 587 layouts originais foram preservados.

## Novos grupos e interiores

- A sala dos fundos da Casa dos SÃ¡bios usa o primeiro Ã­ndice do grupo 46.
  Entre pela Casa dos SÃ¡bios em Ecruteak e use a passagem no canto superior
  esquerdo. A porta externa secundÃ¡ria do mapa de referÃªncia continua sem
  acesso direto. Quatro visitas conferiram as dicas sobre a reaÃ§Ã£o do
  acompanhante em inglÃªs e portuguÃªs, com amizade 70 e 255.
- As trÃªs recepÃ§Ãµes de tendas em Fallarbor, Verdanturf e Slateport oferecem
  perguntas sobre batalhas em dupla e consulta de EVs. Os torneios seguem
  pendentes. Mossdeep tem uma atividade de perguntas, sem minijogo multiplayer.
- Os dois andares da casa de eventos de Sootopolis permitem ida e volta pela
  escada. O subsolo explica o limite da Fita de EsforÃ§o. A visita especial
  de treinador ainda falta.
- Goldenrod e Mauville compartilham a planta e as mÃ¡quinas do salÃ£o de jogos.
  O teste comprou 50 e 500 moedas, conferiu saldo e cancelamento. NÃ£o cobriu
  uma partida completa. A roleta permanece fechada.
- `test_hoenn_halls.py` cobre essas seis entradas de Hoenn e o salÃ£o de
  Goldenrod em 18 percursos por idioma, com 366 comandos em cada bateria.
  `test_sage_annex.py` cobre a passagem entre os grupos 44 e 46.

## ServiÃ§os e residÃªncias

- As 22 casas comuns de Johto reutilizam trÃªs plantas mobiliadas. A residÃªncia
  da Rota 30 com o Sr. PokÃ©mon Ã© separada.
- Em Hoenn, 48 moradores foram visitados nos dois idiomas. Outros quatro
  serviÃ§os permitem reaprender um golpe em Fallarbor, apagar um golpe em
  Lilycove, consultar a amizade em Verdanturf e abrir o avaliador de nomes em
  Slateport. O teste do avaliador foi cancelado antes de confirmar o apelido.
- Rustboro tem uma escola com perguntas e cinco apartamentos. O estaleiro de
  Slateport tem dois pisos. O fÃ£-clube responde Ã  Fita de EsforÃ§o.
- O teste de acompanhantes verificou 163 posiÃ§Ãµes e o menu do elevador. Inclui
  o motel, o terraÃ§o de Lilycove e a casa do Sr. PokÃ©mon. NÃ£o cobre todos os
  quadros das transiÃ§Ãµes.

## Como repetir

Para comparar a Ã¡rvore atual com os Ã­ndices anteriores Ã  ampliaÃ§Ã£o, execute
`python -B scripts/audit_region_save_ids.py d0dae22f` na raiz. Troque a revisÃ£o
para auditar outro ponto de partida. MudanÃ§as de planta aparecem na lista
de mapas que exigem teste de recarga. O programa interrompe a verificaÃ§Ã£o
se uma posiÃ§Ã£o anterior de grupo, mapa, saÃ­da ou NPC mudar.


Na raiz do repositÃ³rio, execute `python -B -m unittest scripts.test_region_warp_graph scripts.test_hoenn_doors`.
O teste confere os Ã­ndices e as coordenadas dos destinos. Duas passagens
da Seafloor Cavern voltam Ã  entrada e uma no quarto de New Bark aponta ao
prÃ³prio mapa. Essas trÃªs exceÃ§Ãµes sÃ£o explÃ­citas. A verificaÃ§Ã£o estrutural
nÃ£o prova que os caminhos estejam livres de obstÃ¡culos.

Na pasta `games/super-fire-red/scripts`, use uma compilaÃ§Ã£o descartÃ¡vel
separada por execuÃ§Ã£o. Os scripts instrumentam os fontes da cÃ³pia.

```sh
python3 -B test_overlay_memory.py "$BUILD_MEMORIA"
python3 -B test_sage_annex.py "$BUILD_SABIOS"
python3 -B test_hoenn_halls.py "$BUILD_SALOES" --ptbr
python3 -B test_devon_services.py "$BUILD_DEVON" --tour --ptbr
python3 -B test_lilycove_shops.py "$BUILD_LOJA" --all-items
python3 -B test_lilycove_exits.py "$BUILD_SAIDA"
python3 -B test_interior_save.py "$BUILD_SAVE"
python3 -B test_goldenrod_resume.py "$BUILD_ANTIGO" "$BUILD_NOVO"
python3 -B test_lavaridge_spring.py "$BUILD_TERMAS"
python3 -B test_hoenn_ports.py "$BUILD_BALSAS"
python3 -B test_johto_towers.py "$BUILD_TORRES"
```
