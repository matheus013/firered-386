# Interiores de Johto e Hoenn

## Revisão de interiores e enigmas

O levantamento usa os tipos de mapa do G World. Há 149 interiores em Johto
e 196 em Hoenn. Todos os 345 têm ao menos um evento de objeto, cenário ou
coordenada. Antes da revisão, 15 não tinham nenhum desses eventos.

| Subsolo | Com evento local | Só passagem | Total |
|---|---:|---:|---:|
| Johto | 26 | 27 | 53 |
| Hoenn | 48 | 27 | 75 |

As 54 passagens têm pelo menos duas saídas ou conexões registradas.
O [teste de cobertura](../../scripts/test_interior_notes.py) também compara
a conectividade da malha de colisão com e sem os objetos nos 31 mapas com novos objetos.
Ele não simula elevação, correntes, requisitos de história ou todas as ações de campo.
Os mapas salvos em Git são a referência. Ao reimportar bases antigas, rode
o teste para detectar perda dos novos objetos.

### Percursos e descobertas

- **Dragon’s Den.** Quem hesitar na entrevista pode consultar o cais
  junto à porta e voltar ao ancião. O novo ramo preserva o prêmio único.
- **Seafloor Cavern.** A sala 8 permite testar a interpretação do medidor
  antes da válvula da sala 9. A resposta não avança a história por si só.
  Após liberar a saída de vapor, a engenheira aponta para o registro Magma.

- **Alph.** Leia os dois portões e examine a placa no laboratório. O pesquisador
  pede a terceira linha da sequência. As quatro câmaras de palavras guardam
  fragmentos independentes. Confirme a cópia de cada palavra e volte ao
  laboratório para ganhar uma Star Piece uma vez. A ordem é livre e as
  passagens continuam abertas. Se a mochila estiver cheia, volte depois.
- **Rota 47.** Placas e um montanhista identificam os três patamares da
  Cliff Edge Cave. Em Union Cave há uma pista para os dois acessos a Alph.
- **Hoenn.** A pista da Altering Cave ajuda a resolver a pergunta na sala
  de Steven. No fundo de Scorched Slab, resolva o enigma da sombra para
  receber uma Sun Stone. O registro Magma acompanha a entrega das cartas
  e a inspeção da válvula, mantendo a retirada tardia do emblema.
- **Edificações.** Há bilhetes nos cinco corredores da Liga, orientações
  nos subsolos de Lavaridge e Sootopolis e pistas no esconderijo Rocket e
  na Radio Tower. As esculturas do museu de Lilycove têm descrições distintas.

### Testes pontuais

No mGBA, `test_slab_study.py` passou em 14 cenários em inglês e 14 em PT-BR,
incluindo respostas certas e erradas, as quatro inscrições, a placa restaurada
e revisitas com recompensa recebida. Os estados são preparados separadamente.
O teste não percorre as quatro câmaras em sequência no mesmo save nem força
a mochila cheia. `test_alph_chambers.py` confirmou oito percursos e
`test_minor_caves.py` confirmou cinco. A suíte das torres prepara a cura
de Ampharos antes de testar o quiz de Olivine.

Outros percursos aprovados durante a revisão incluem Ice Path, Whirl Islands,
Slowpoke Well, Granite Cave, Union Cave, Sealed Chamber, selos dos Regis,
Trick House, ginásios, Liga de Hoenn, Trainer Hill e Safari de Johto.
O conjunto é uma amostra com pontos de partida preparados.

Cada percurso usa uma cópia descartável da compilação de GBA no mGBA.
Os testes preparam a posição inicial, o idioma, a equipe e o inventário.
Quando o ponto de partida é a rua, o teste atravessa portas e escadas
pelos controles do jogo. A validação de saves antigos cobre um caso em
Goldenrod. A campanha completa continua sem validação.

## Lendários e esconderijos

Na Burned Tower B1F, Raikou, Entei e Suicune aparecem em posições fixas no nível 65. No Normal, capture os três. No Hardcore ativo, vencer cada batalha também conta para liberar os próximos encontros, pois o trio divide uma única área de captura. A fuga não conclui o evento. Depois procure Ho-Oh no telhado da Bell Tower e Lugia nas Whirl Islands, ambos no nível 70.

Depois da válvula na Seafloor Cavern, desça o Mt. Chimney por Jagged Pass e procure o registro de carga no primeiro andar da base Magma. Vá de Surf até a caverna a nordeste de Lilycove e procure o cientista na base Aqua. Volte à base Magma e fale com o cientista no 4F. Encontre o marinheiro no B2F da base Aqua. A missão libera duas pedras, uma no B1F da Cave of Origin para Groudon e outra na sala 9 da Seafloor Cavern para Kyogre. Ambos aparecem no nível 70, em qualquer ordem. O nocaute conclui o encontro no Hardcore. O Normal permite tentar novamente.

Resolva os encontros de Groudon e Kyogre para ativar a pedra de Rayquaza no topo do Sky Pillar. Depois, procure Latios ao lado do Centro Espacial de Mossdeep e Latias perto do Centro Pokémon de Pacifidlog, em qualquer ordem. Os três aparecem no nível 70.

As câmaras de Regirock (Desert Ruins, Rota 111), Regice (Island Cave, Rota 105) e Registeel (Ancient Tomb, Rota 120) têm identificadores de área próprios para o Hardcore. As três câmaras usam enigmas próprios. Examine a pedra de lados diferentes seguindo a pista. Errar reinicia a sequência. Depois de abrir o selo, examine a pedra novamente para iniciar o encontro de nível 70.

Após derrotar o administrador Rocket na Radio Tower, fale com a DJ no 5F em Goldenrod. Ouça o ancião no santuário de Dragon’s Den e volte à DJ para encerrar o programa. A resposta correta rende um Dragon Fang. Em Hoenn, depois de Rayquaza, procure o cientista no 2F do Centro Espacial de Mossdeep e retransmita o sinal no 2F do estaleiro de Slateport para receber um PP Up.

Em Johto, após a missão da Radio Tower, ouça o rádio com o cientista na sala de Giovanni em Tohjo Falls. Examine o santuário de Ilex Forest para chamar Celebi no nível 70. A missão do rádio é o requisito. As pistas de Elm sobre Celebi aparecem depois das pistas dos demais lendários.

A geografia dos esconderijos cobre oito mapas Magma e três Aqua. A missão se concentra nas válvulas e na carga. A validação não cobre uma campanha inteira com todos os confrontos e itens.

| Teste local no mGBA | Cobertura |
|---|---|
| test_johto_legends.py | Nove casos por idioma. Cinco capturas com Master Ball, duas condições de bloqueio, ausência após captura e fuga. Seleção de ações instrumentada. |
| test_johto_legend_ko.py | Raikou derrotado nos dois modos, sem captura. Só o Hardcore registra a vitória na missão. |
| test_jagged_pass.py | Oito percursos, incluindo cume → base Magma → Rota 112 e costa de Lilycove → cientista Aqua. |
| test_hideout_logs.py | Sete casos por idioma, incluindo ordem, repetições, avanço de 11 para 12 e 13 e retomada após salvar na base Aqua. |
| test_johto_retreats.py | Entrada, interação e saída no portão da Rota 40, Embedded Tower e sala de Giovanni em Tohjo Falls. A saída norte agora leva a Trainer Hill. |
| test_story_hints.py | Quinze estados de Elm e 22 de Birch por idioma, com comparação das telas de diálogo. |
| test_follower_corner.py | Lapras, Kabuto, Omanyte e Voltorb deslizam para os lados quando param. Cada um foi testado em uma orientação diferente. O teste confere 80 amostras por espécie e inclui Pikachu como controle. Continuam disponíveis 27 espécies com vistas direcionais. |
| test_hideout_floors.py | 54 transições internas verificadas separadamente. O painel do cais Aqua oferece um atalho de mão única. |
| test_hideout_walk.py | Do contato no primeiro andar ao contato final e de volta, com partida preparada por sentido. Magma exigiu 300 e 297 comandos. Aqua exigiu 127 e 34. |
| test_hideout_logs.py --depths | Sete casos por idioma para as etapas 13 a 15. Inclui bloqueio, repetição e recarga no B2F. |
| test_hoenn_legends.py | Doze casos por idioma, incluindo captura, fuga e nocaute em ambos os modos. |
| test_celebi.py | Oito casos por idioma, incluindo rádio, altar, fuga e captura. Não cobre a caminhada entre Tohjo Falls e Ilex Forest. |
| test_follower_corner.py --bound | Pidgey, Pidgeot, Spearow e Fearow viram em saltos alternados. Foram conferidos 80 quadros por espécie e um controle com Lapras. |
| test_dragon_broadcast.py | Nove cenários por idioma, incluindo recompensa e retomada. Não cobre a viagem inteira de Goldenrod a Blackthorn. |
| test_sky_relay.py | Oito cenários por idioma com erro, nova tentativa, prêmio e recarga. Posições preparadas em cada cidade. |
| test_regi_seals.py | Três sequências por idioma com erro e acerto. O teste separado de batalhas prepara selos abertos. |
| test_minor_caves.py | Altering Cave pela Rota 103, Scorched Slab pela Rota 120 com Surf e três entradas da Rota 47. |
| test_follower_affection.py | Sete casos de amizade. Os 27 sprites direcionais viram durante o cumprimento duplo a partir de 220 de amizade. |
| test_trainer_hill.py | Do portão da Rota 40 de Johto até o telhado e de volta em 204 comandos. Quatro duplas em PT-BR com atributos aumentados para o teste, registro do prêmio e uma unidade de Leftovers. Faltam cronômetro, elevador, pátio e revanche. |
| test_hoenn_legends.py --sky | 19 cenários por idioma para Rayquaza, Latios e Latias. A subida de Sky Pillar desde a Rota 131 e o retorno também passaram em 298 comandos. |
| test_hoenn_legends.py --regis | 15 cenários por idioma com captura, ausência após captura, fuga e nocaute nos dois modos. As ações de batalha foram instrumentadas. |
| test_regi_doors.py | Três entradas até as pedras e volta. Um quarto caso começa de Surf e desembarca na ilha da Rota 105. |
| test_follower_corner.py --bound pikachu --glance | Passos laterais nas duas direções. Testes com Pikachu, Lapras, Chansey e Pidgeot cobrem as quatro orientações da trilha. |

A auditoria de IDs sobre `884ee650` não encontrou mapas antigos deslocados. A compilação sem os controles de teste iniciou por 900 quadros no mGBA. O uso estático foi de 249.652 bytes de EWRAM e 29.824 bytes de IWRAM.

## Cavernas de Johto

Os três percursos começam em um ponto externo preparado pelo teste. O mGBA
recebe comandos de movimento e de Surf, com repelente e treinadores inativos.

| Teste | Percurso de ida e volta | Limites |
|---|---|---|
| `test_dragons_den.py` | 230 comandos do ginásio de Blackthorn ao santuário, com quatro usos de Surf. | A entrada, a caverna e o santuário usam o marcador de Blackthorn. Sem evento do ancião. |
| `test_ice_path.py` | 378 comandos entre a Rota 44 e Blackthorn pelos cinco mapas. | A queda virou escada bidirecional, o piso rachado permanece estável e uma rocha já está posicionada no B2F. |
| `test_union_cave.py` | 268 comandos da Rota 33 até o lago no B2F, incluindo três pares de escadas. | As duas passagens para Alph têm teste próprio com Surf. |

O teste `test_johto_cave_save.py` grava em terra firme no santuário de
Dragon’s Den, no B4F de Ice Path e no B2F de Union Cave. Em cada caso,
o mGBA reinicia, lê o save e o personagem alcança a saída por comandos
do jogo. O teste não cobre gravação durante o Surf.

Após o piloto de Johto, aplique `scripts/install_dragons_den.py`,
`scripts/install_ice_path.py` e `scripts/install_union_cave.py` nessa ordem,
a partir da raiz. A repetição dos três instaladores não alterou arquivos.
Os novos andares cobrem a geografia. Ainda faltam eventos e encontros.

## Lago, teleférico e válvulas

Em Lake of Rage, fale com o senhor na margem sul para chamar o Gyarados vermelho de nível 65. A conversa é opcional, inclusive antes de concluir a missão da rádio. A captura encerra o evento. Fugir ou nocautear permite chamar novamente no modo normal. As regras de captura do Hardcore continuam valendo.

Em Hoenn, depois dos confrontos no estaleiro, use a plataforma da estação na Rota 112. A viagem usa uma transição direta entre os dois interiores. No cume do Mt. Chimney, procure o pesquisador. A pista orienta a escolha no painel da sala 9 da Seafloor Cavern, sob a Rota 128. A solução rende um Shell Bell uma única vez. O caminho ao sul leva a Jagged Pass. As animações do vagão e da lava continuam pendentes.

As creches das Rotas 34 e 117 usam o serviço da Rota 5 de Kanto. A retirada imediata custa 100. O teste de transação selecionou Eevee pelo menu, verificou a retirada e confirmou o saldo final de 900 a partir de 1.000 em cada filial. Não foi testado deixar em uma região e retirar em outra.

| Script de teste | Evidência local no mGBA |
| --- | --- |
| test_red_gyarados.py | Seis casos por idioma, incluindo fuga, nocaute, nova tentativa, captura com Master Ball, PC e gravação. O teste automatiza a escolha da bola no controlador de batalha. |
| test_hoenn_tram.py | Três percursos, incluindo a volta ao ponto inicial na Rota 112 |
| test_chimney_trails.py | 136 comandos no cume e 126 na caverna, com pontos iniciais independentes |
| test_chimney_valves.py | Oito casos por idioma, incluindo erro e recompensa única após recarregar |
| test_story_hints.py | Sete situações de Elm e oito de Birch por idioma |
| test_regional_daycare.py e test_daycare_transaction.py | Seis visitas e duas transações por idioma |

O teste estático `scripts/test_follower_coverage.py` confere as atribuições das 386 espécies. Há 27 sprites de campo, 27 iniciais e evoluções com rotina por família e 332 ícones com movimentos tabelados. Isso não garante sprites direcionais inéditos para todas as espécies. No mGBA, o perfil `--summit` passou em 95 casos. Os perfis `--glyphs` e `--alphabet` verificaram Rattata, Unown e as 28 formas da espécie.

## Invasão e confrontos

Após receber a Nugget do DJ, volte ao terceiro andar da Radio Tower e use a escada sul. No estúdio leste do quinto andar, derrote o vigia Rocket antes de enfrentar a chefe. A pista do DJ também aparece em saves que já receberam a recompensa. Elm atualiza a orientação após a primeira vitória.

Depois de resolver o caso da boia, procure o marinheiro à esquerda no segundo andar do estaleiro de Slateport. Vença o agente Aqua para desafiar o montanhista Magma à direita. Birch acompanha as etapas 7 e 8. Na etapa 9, Birch indica o teleférico da Rota 112.

| Teste | O que foi verificado |
| --- | --- |
| test_rocket_invasion.py | Rua de Goldenrod, subida, duas batalhas em dupla e volta à rua |
| test_rocket_pair.py | Recusa dos dois confrontos com um único Pokémon apto |
| test_hoenn_scouts.py | Ordem dos dois confrontos em dupla no estaleiro e nova conversa sem revanche |
| region_battle_save.py | Após as vitórias, gravação e leitura das duas marcas de cada região e da etapa da missão em outra inicialização |
| test_story_hints.py | Seis situações por professor, em inglês e português |
| test_johto_road_homes.py | Visita, conversa e saída em seis casas nos dois idiomas |

O mGBA iniciou os testes com progresso preparado e equipe reforçada. Ainda faltam a avaliação de dificuldade, a recuperação após derrota e os percursos completos das campanhas. A invasão abrange o estúdio leste. Os encontros do estaleiro continuam a missão da boia.

As seis casas ficam nas Rotas 26 (duas), 27, 28 e no Lake of Rage (duas). Os moradores dão orientações locais. O teste nativo de projeção verifica a posição de cada porta da Rota 26 no mapa regional.

O perfil `--sky` de `test_starter_motion.py` cobre nove acompanhantes que flutuam ao vento e oito que se deslocam lateralmente. Passaram 74 casos com controle, mudança de direção, interrupção e Surf.

## Missões e fazenda

Em Johto, examine o painel no primeiro subsolo da loja de Mahogany. Leve a frequência ao técnico no terceiro subsolo e decida se quer cortar a transmissão. O DJ no quinto andar da torre de Goldenrod entrega uma Nugget pela restauração. Depois de vencer Silver, Elm dá pistas conforme a etapa. A missão pode começar pelo painel sem falar com Elm.

Em Hoenn, vença May e procure a recepção da Devon em Rustboro. O engenheiro no térreo do estaleiro de Slateport explica como distinguir a boia falsa. Ajude o navegador no andar superior a escolher a sinalização segura para receber três Dive Balls. Birch acompanha o objetivo atual.

Na Rota 39, a casa vende Moomoo Milk por 500. No celeiro, o jogador ouve o rebanho e recebe uma indicação da loja. Ainda não há animais visíveis.

| Teste no mGBA | Casos por idioma | Cobertura |
| --- | ---: | --- |
| test_johto_relay.py | 8 | Painel, recusa, aceite, recompensa única e retomada |
| test_hoenn_beacon.py | 9 | Ordem dos eventos, resposta incorreta, recompensa e retomada |
| test_story_hints.py | 8 | Três etapas por professor e diálogo após concluir |
| test_johto_farm.py | 3 | Compra e retorno pelas duas portas do celeiro |

Os 56 casos em inglês e PT-BR começam em posições preparadas. Faltam viagens contínuas entre cidades. Os testes não validam as campanhas completas.

O perfil `--woodland` de `test_starter_motion.py` acrescenta 10 pequenos saltos e 9 fintas. Passaram 82 casos com controle, interrupções, orientação horizontal e Surf.

## Safari, Mt. Silver e Equipe Rocket

O lote acrescenta 21 mapas, 36 saídas e 20 conexões direcionadas. Os testes de percurso no mGBA usaram partidas preparadas e comandos de movimento. Cada linha representa uma ida e volta independente.

| Script em games/super-fire-red/scripts | Trajeto | Comandos |
| --- | --- | ---: |
| test_johto_safari.py | Rota 48, portão, recepção, pátio e seis habitats | 388 |
| test_silver.py | Rota 28, exterior, três pisos e cume com neve | 386 |
| test_rocket_radio.py | Rua de Mahogany, loja e seis pares de escadas pelos três subsolos | 318 |
| test_rocket_radio.py | Goldenrod até o estúdio oeste do quinto andar | 86 |
| test_rocket_radio.py | Goldenrod até o estúdio leste do quinto andar | 78 |

O caminho do Mt. Silver dispensa Rock Climb. Red e o restante da história da Equipe Rocket continuam pendentes. O quiz da torre passou em seis casos em português.

### Centros, salas laterais e captura

Mais dois mapas abrem os Centros do portão da Safari e do Mt. Silver. O mGBA confirmou cura, recuperação de PP e retorno ao exterior. O editor abriu e fechou nos 27 Centros da expansão. O teste de treinamento cobriu os 46 contadores de três usos do Hardcore, inclusive após reiniciar.

Em Mt. Silver, a elevação da margem entre as cachoeiras impedia o Surf. O teste `test_silver_rooms.py` percorreu as duas salas laterais e voltou à Rota 28 em 383 comandos com Surf, HM07 e a insígnia necessária. A mudança corrige a circulação. Itens e encontros próprios dessas salas continuam pendentes.

A entrada da Safari de Johto é gratuita e automática ao entrar no primeiro habitat. A visita começa com 30 bolas e 600 passos. Os seis habitats têm tabelas terrestres. Três têm água utilizável. A tabela aquática de Top Mid não tem água acessível. O teste `test_johto_safari_capture.py` registrou um Magnemite de nível 23 na grama de Low Mid, duas bolas gastas e a entrada na equipe. Ainda falta testar capturas nos outros cinco habitats, Surf, pesca e envio ao PC com equipe cheia.

O percurso de 388 comandos sem encontros verificou a redução dos passos sem reposição ao trocar de área e a limpeza dos contadores ao sair. `test_safari_exit.py` acionou o script de saída, esgotou o último passo e simulou os resultados de sucesso e falha da última bola. Nos quatro casos os contadores foram zerados e o jogador pôde andar no pátio de Johto. As duas situações da última bola ainda precisam de reprodução em batalha completa.

O perfil `--greetings` de `test_starter_motion.py` cobre nove saudações e seis saltos duplos. Os 66 casos incluem controle, interrupções, direção lateral e Surf.

O único mapa já registrado que mudou de layout em relação a c047792d foi a loja de Mahogany. O teste `test_mahogany_save.py` reproduz o piso e a área visível salvos na versão anterior e compara com um save atual. Após reiniciar, ambos permitem descer ao esconderijo e voltar à rua. A migração descarta a cópia antiga do piso apenas nessa loja. A leitura da área visível agora respeita o limite do vetor em todo o jogo. Após a correção, os testes de retomada também passaram em Slowpoke Well, Mt. Mortar, Rota 41 durante o Surf, Dragon’s Den, Ice Path e Union Cave.

O teste `scripts/test_region_warp_graph.py` verifica caminhos de ida e volta entre as cidades iniciais e os mapas registrados, incluindo quedas por script em Alph. Essa análise não verifica colisões nem requisitos de história.

O perfil `--caves` de `test_starter_motion.py` cobre 15 acompanhantes em duas animações de espera. Passaram 66 casos com controle, interrupções, mudanças de direção e Surf.

## Cavernas e ilhas

O lote acrescenta 11 mapas e 54 saídas. Os scripts em `games/super-fire-red/scripts` passaram no mGBA em percursos separados com posição inicial preparada, HMs, repelente e treinadores já vencidos.

| Teste | Percurso verificado | Comandos |
| --- | --- | ---: |
| test_slowpoke_well.py | Centro de Azalea até a margem oposta de B2F e volta, com Surf nos dois pisos | 300 |
| test_mortar.py | Rota 42, 1F sul, B1F, 1F norte, 2F e retorno pela cachoeira | 335 |
| test_mortar_falls.py | Subida com HM07 e insígnia 7, seguida de descida | 82 |
| test_whirl.py --city | Centro de Cianwood, quatro entradas da Rota 41 e retorno ao Centro | 424 |
| test_whirl_deep.py | Praia sudeste até a câmara de Lugia e volta pela mesma entrada | 598 |

`test_johto_island_save.py` gravou e recarregou em Slowpoke Well B2F, Mt. Mortar 2F e durante o Surf na Rota 41. Cada ponto teve uma etapa de gravação e uma de retomada após reiniciar.

Os testes cobrem circulação. Faltam rotas alternativas entre escadas, eventos de história, NPCs, itens e encontros comuns. O teste de Lugia começa na câmara. A campanha completa segue sem validação.

Os acompanhantes receberam 14 animações de nado e 13 de pulsação suave com duas poses. Os 64 casos de movimento no mGBA incluem curvas, interrupções e Surf na Rota 107.

## Ruínas de Alph e torres de Ecruteak

| Teste no mGBA | Percurso | Limite |
|---|---|---|
| `test_alph.py` | Portões das rotas 32 e 36, laboratório, subsolo e dois acessos de Union Cave. | Os marcadores usam as rotas vizinhas. |
| `test_alph_surf.py` | 236 comandos da Rota 33 até as duas clareiras via Union Cave e de volta com Surf. | Repelente e treinadores inativos. |
| `test_alph_chambers.py` | Quatro percursos pelas salas de inscrições até o subsolo e quatro retornos pela porta de entrada. | Portas abertas. Inscrições e prêmio testados em `test_slab_study.py`. |
| `test_burned_tower.py` | 175 comandos do ginásio à queda no piso central e de volta pela escada lateral. | O buraco fica aberto antes dos eventos de história. |
| `test_bell_tower.py` | 493 comandos da rua até o telhado e de volta pelas salas dos sábios, Bellchime Trail e nove andares. | Telhado diurno, sem eventos de história. A entrada fica no anexo dos sábios. |
| `test_johto_tower_save.py` | Gravação, reinicialização, leitura da memória flash e saída no B1F da Burned Tower, no 8F da Bell Tower e na quarta sala de inscrições. | Um ponto por local. |

Os instaladores `scripts/install_burned_tower.py`, `scripts/install_alph.py` e
`scripts/install_bell_tower.py` reutilizam o registro de mapas versionado.
Reaplicar os três na árvore atual preserva os índices. Ao regenerar Union Cave,
reaplique o instalador de Alph para reconectar as duas saídas. A contagem
de saídas usa os registros de mapa e exclui quedas acionadas por script.

## Pontos de interesse

| Local | O que foi verificado | Limite |
|---|---|---|
| Ginásios de Johto | `test_johto_gyms.py` verifica as oito entradas e saídas e percorre o corredor central de Olivine até o pedestal. Há testes dos outros sete percursos. | Sem batalhas de líderes. Os percursos começam na rua de cada ginásio. |
| Violet | `test_johto_switches.py` testa duas passarelas e as colisões em 74 comandos de ida e volta. | Usa interruptores de piso, sem elevador vertical. |
| Cianwood | Três interruptores abrem a subida em sequência. O percurso de 88 comandos verifica a passagem em cada etapa. | Sem animação de cachoeira. |
| Mahogany | `test_mahogany_ice.py` percorre os dois campos de gelo em 43 comandos. A análise estática encontrou saída nos 121 pontos de parada alcançáveis. | A rocha em (17, 23) faz o papel do treinador ausente. Rever ao incluir os treinadores. |
| Goldenrod | `test_goldenrod_gym.py` testa as duas ordens dos interruptores e a colisão com os bloqueios ainda fechados. A guia explica o objetivo em inglês e PT-BR. | Os dois interruptores são uma adaptação local do labirinto. |
| Saves de ginásio | `test_johto_gym_save.py` grava, reinicia o mGBA, carrega e volta à rua em Violet, Cianwood, Goldenrod e Mahogany. | Um ponto de gravação por ginásio, incluindo o primeiro interruptor de Goldenrod e a passarela de Violet. |
| Azalea | `test_johto_platforms.py` cobre o percurso da rua ao pedestal e de volta em 48 comandos e verifica seis pares de paradas nos dois sentidos. | Os trilhos seguem trajetos fixos. |
| Blackthorn | 172 comandos da rua ao pedestal e de volta. `test_blackthorn_save.py` salva na quarta ponte, reinicia o mGBA, carrega e volta à rua. | Quatro pontes se estendem em sequência. Sem rotação de tabuleiro. |
| Ecruteak | `test_ecruteak_ridge.py` valida uma queda, a recuperação e o trajeto até o pedestal e de volta. A camada escura fica atrás do jogador. | 102 posições de queda configuradas. O teste exercita uma delas. |
| Trem Goldenrod–Saffron | `test_goldenrod_station.py` verifica ida e volta, cancelamentos e diálogos em EN e PT-BR. Para embarcar no portão norte de Saffron é preciso vencer a Liga e visitar Goldenrod antes. Ambos os bloqueios foram testados. | A viagem gratuita usa efeitos sonoros e escurecimento da tela. Kanto usa o portão da Rota 5. |
| Granite Cave | `test_granite_cave.py` percorre os quatro mapas em 350 comandos da Rota 106 à sala de Steven e de volta, com 13 capturas. | Sem encontros no teste, evento de Steven ou piso quebrável. Escadas opcionais fora do percurso ainda precisam de testes. |
| Devon em Rustboro | Cinco funcionários nos três andares. Quatro percursos desde a rua com 509 e 510 EVs nos dois idiomas. A segunda conversa não entrega a fita novamente. | Sem recarregar o save. A missão de entregas ainda falta. |
| Casa do Sr. Pokémon | Oito visitas desde a Rota 30. Placa, diário e quatro faixas de amizade nos dois idiomas. | Sem missão do ovo. |
| Loja de Lilycove | Dez balcões, diretório, elevador e duas máquinas de bebidas. 236 compras com retorno à rua. Cada idioma cobriu as 54 posições da lista nos dois modos e dez ofertas adicionais de Rare Candy no Hardcore. | O quinto andar vende doze tipos de papel de carta. As bases secretas e decorações estão pendentes. |
| Lavaridge | Passagem da rua pelo Centro até as águas termais e volta. Loja de ervas com Rare Candy no Hardcore. | O banho não restaura HP. |
| Slateport e Lilycove | Sete cenários em cada idioma com balsa gratuita após a Liga, cancelamento, bloqueio e visita ao motel. Cinco regressões da balsa de Vermilion. | O motel não cura a equipe. As ilhas Sevii não foram verificadas individualmente. |
| Rota 119 | Casa e dois andares do Instituto do Clima. Consulta com e sem Surf. Compras das TMs 18, 11, 07 e 37. | Sem evento de Castform. |
| Rotas 104, 114, 116, 123 e 124 | Sete interiores e quinze casos por idioma. Duas lojas, PC de Lanette e troca de quatro cores de fragmentos por pedras. Inclui mochila cheia e recusa da primeira cor. | Sem navegar com Briney. A passagem do pesquisador está bloqueada. |
| Goldenrod e Olivine | Troca de vale por bicicleta, café e PC de Bill. 28 percursos com recusa, bloqueio, conversa e terminal. | O teste do PC verifica abertura e fechamento. Falta mover Pokémon entre caixas. |
| Violet, Goldenrod e Olivine | Torre Bellsprout, Torre de Rádio e Farol com três pisos cada. Doze subidas e descidas com duas respostas possíveis no topo. | Versões compactas, sem batalhas nem recompensas. |
| Azalea, Violet e Goldenrod | 48 casos na escola, na casa de Kurt e na floricultura. | Kurt vende cinco bolas. Não fabrica bolas de Apricorn. |

## Compras, deslocamento e persistência

- Lilycove passou por mais 20 casos com saldo insuficiente, mochila cheia,
  cancelamento e duas compras seguidas no mesmo atendimento. A correção de
  quantidade usa 32 bits até aplicar o teto de 99. Com $65.536 no Hardcore,
  a seta para baixo agora seleciona 99 Rare Candies por $99. Seis casos
  específicos verificaram o cálculo, inclusive uma compra de TM no Normal.
- A loja de Goldenrod manteve a entrada original e ganhou quatro pisos e
  elevador. O mGBA passou por 83 cenários em inglês e 14 em português.
  A cobertura de todos os 37 itens se restringe à bateria em inglês.
- As duas entradas do subterrâneo de Goldenrod passaram por 30 travessias,
  com sete faixas de amizade e quatro ervas em cada modo. O Teatro de
  Ecruteak e a Casa dos Sábios tiveram dez visitas nos dois idiomas.
- A ciclovia da Rota 110 passou por 700 passos divididos em quatro viagens,
  duas a pé e duas de bicicleta, sem reposicionamento durante o percurso.
  Os encontros estavam desativados. Em Cerulean e Mauville, 28 casos
  verificaram o vale. A correção evita perdê-lo com a mochila cheia,
  mas não restitui vales de saves já afetados.
- O salão de concursos de Lilycove permite visita e avaliação de amizade.
  A competição e a missão da Equipe Rocket em Goldenrod seguem pendentes.
- O teste de persistência fez seis gravações e seis retomadas após reset.
  Chamou a rotina de save diretamente após gravar o estado do mapa, sem
  usar o menu. Validou modo, idioma, posição, saída, fita na Devon e
  saldo e papel de carta no quinto piso de Lilycove. O terceiro local
  foi a casa do Sr. Pokémon. Não usou saves pessoais.
- O teste de compatibilidade gerou um save de 128 KiB na loja antiga de
  Goldenrod. O novo jogo o carregou com a planta anterior. Ao sair e
  entrar, apareceram a escada e a atendente. O teste alcançou o segundo
  piso e retornou à rua. Comparados a `d0dae22f`, os índices dos mapas,
  as saídas anteriores e os 587 layouts originais foram preservados.

## Novos grupos e interiores

- A sala dos fundos da Casa dos Sábios usa o primeiro índice do grupo 46.
  Entre pela Casa dos Sábios em Ecruteak e use a passagem no canto superior
  esquerdo. A porta externa secundária do mapa de referência continua sem
  acesso direto. Quatro visitas conferiram as dicas sobre a reação do
  acompanhante em inglês e português, com amizade 70 e 255.
- As três recepções de tendas em Fallarbor, Verdanturf e Slateport oferecem
  perguntas sobre batalhas em dupla e consulta de EVs. Os torneios seguem
  pendentes. Mossdeep tem uma atividade de perguntas, sem minijogo multiplayer.
- Os dois andares da casa de eventos de Sootopolis permitem ida e volta pela
  escada. O subsolo explica o limite da Fita de Esforço. A visita especial
  de treinador ainda falta.
- Goldenrod e Mauville compartilham a planta e as máquinas do salão de jogos.
  O teste comprou 50 e 500 moedas, conferiu saldo e cancelamento. Não cobriu
  uma partida completa. A roleta permanece fechada.
- `test_hoenn_halls.py` cobre essas seis entradas de Hoenn e o salão de
  Goldenrod em 18 percursos por idioma, com 366 comandos em cada bateria.
  `test_sage_annex.py` cobre a passagem entre os grupos 44 e 46.

## Serviços e residências

- As 22 casas comuns de Johto reutilizam três plantas mobiliadas. A residência
  da Rota 30 com o Sr. Pokémon é separada.
- Em Hoenn, 48 moradores foram visitados nos dois idiomas. Outros quatro
  serviços permitem reaprender um golpe em Fallarbor, apagar um golpe em
  Lilycove, consultar a amizade em Verdanturf e abrir o avaliador de nomes em
  Slateport. O teste do avaliador foi cancelado antes de confirmar o apelido.
- Rustboro tem uma escola com perguntas e cinco apartamentos. O estaleiro de
  Slateport tem dois pisos. O fã-clube responde à Fita de Esforço.
- O teste de acompanhantes verificou 163 posições e o menu do elevador. Inclui
  o motel, o terraço de Lilycove e a casa do Sr. Pokémon. Não cobre todos os
  quadros das transições.

## Como repetir

Para comparar a árvore atual com os índices anteriores à ampliação, execute
`python -B scripts/audit_region_save_ids.py d0dae22f` na raiz. Troque a revisão
para auditar outro ponto de partida. Mudanças de planta aparecem na lista
de mapas que exigem teste de recarga. O programa interrompe a verificação
se uma posição anterior de grupo, mapa, saída ou NPC mudar.


Na raiz do repositório, execute `python -B -m unittest scripts.test_region_warp_graph scripts.test_hoenn_doors`.
O teste confere os índices e as coordenadas dos destinos. Duas passagens
da Seafloor Cavern voltam à entrada e uma no quarto de New Bark aponta ao
próprio mapa. Essas três exceções são explícitas. A verificação estrutural
não prova que os caminhos estejam livres de obstáculos.

Na pasta `games/super-fire-red/scripts`, use uma compilação descartável
separada por execução. Os scripts instrumentam os fontes da cópia.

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

## Faraway Island e Centro Espacial

Os scripts cobrem 21 das 21 espécies lendárias e míticas. As alternativas selvagens de Mew, Jirachi e Deoxys permanecem disponíveis após a Liga nos níveis 85 a 90, com chance de 1% por encontro nas respectivas tabelas.

## Testes no mGBA

- Mew, nível 70. Leia o diário de 6 de fevereiro após a Liga e fale com o marinheiro à direita no porto de Slateport. Seis cenários por idioma. O percurso de ida e volta usou 188 comandos com o diário já lido.
- Jirachi, nível 70. Com Rayquaza resolvido, interaja com o cristal. Seis cenários por idioma e 63 comandos na visita ao prédio com retorno.
- Deoxys, nível 30. Após o resgate de Slateport e com o Rainbow Pass, busque o Aurora Ticket no primeiro andar do Centro Espacial. Embarque em Vermilion. Sete cenários por idioma, incluindo a viagem com bilhete preparado. O teste do triângulo começa diante da pedra e completa 11 interações. Foram testados o nocaute e, separadamente, o retorno em modo Normal com a marca de derrota preparada.

As capturas usaram Master Ball em testes instrumentados. Os trechos foram validados separadamente e a campanha completa ainda precisa de uma passagem contínua.

## Rota 114 e Desert Underpass

Entre na casa do pesquisador de fósseis, atravesse o túnel e siga para leste. Quem escolheu Dome no Mt. Moon encontra Helix. Quem escolheu Helix encontra Dome. Sem a escolha de Kanto, a escavação aguarda. A mochila cheia preserva o item para outra tentativa e a coleta bem-sucedida impede uma segunda recompensa.

O mGBA cobriu três transições preparadas em `test_fossil_dig.py` e cinco cenários em `test_underpass_fossil.py`. O NPC mudou de posição na casa. O teste de compatibilidade com o commit `870bffa4` sinaliza essa mudança. A expansão exige uma partida nova.

## Farol, diário de bordo e Trick House

- **Johto.** No 3F do farol de Olivine, descubra por que a luz enfraqueceu. Procure a herbalista na casa a nordeste do ginásio de Cianwood e retorne ao farol. A missão registra o remédio sem ocupar a mochila. O quiz fica disponível após a entrega. Além dos oito cenários por idioma, o teste contínuo abaixo cobre a travessia marítima.
- **Hoenn.** Após o resgate, fale com o navegador no 2F do estaleiro de Slateport. As quatro pistas acompanham a situação do passe, a pesquisa em Mossdeep, o embarque para Birth Island e o registro de Deoxys. O teste compara quatro telas de diálogo por idioma.
- **Rota 110.** Na Trick House, entre pelo pergaminho atrás da mesa e procure o mestre no nordeste do labirinto. O PP Max é único. O teste `test_trick_walk.py` começa diante da entrada, chega ao mestre no passo 50 e retorna à rua no passo 100 sem reposicionar o jogador. Os diálogos e a recompensa foram testados à parte em cinco cenários, incluindo mochila cheia e revisita.

## Olivine, Azalea e Rota 121

- `test_ampharos_walk.py` saiu da rua do farol, subiu ao 3F, atravessou as Rotas 40 e 41 por Surf, encontrou a herbalista em Cianwood e retornou pelo mar para entregar o remédio e sair do farol. O mGBA confirmou os estados 1, 2 e 3 da missão em 590 comandos direcionais, sem teleporte após o posicionamento inicial. Repel ativo e treinadores de rota já vencidos. Corrigidas as barreiras de colisão que sobraram dos antigos pontos de transição marítima.
- Em Azalea, fale com o montanhista em casa, escute o Slowpoke no B1F do poço e volte para receber três Net Balls. Nove cenas por idioma, incluindo bolsa cheia e revisita.
- Na Rota 121, o posto Safari recebe mantimentos após o resgate de Slateport. O pesquisador entrega um Full Restore uma vez. Duas saídas e cinco cenas de atendimento testadas. A reserva abriu na etapa descrita abaixo.

## Ecruteak e Fiery Path

- Em Ecruteak, entre na casa em (19, 40). O pai de um marinheiro acompanha as quatro etapas do farol de Olivine. Quando o filho retorna, ele oferece uma Thunder Stone. Seis cenários por idioma cobrem progresso, mochila cheia e revisita. A reinstalação das casas preserva as missões de Azalea, Cianwood e Ecruteak.
- A Fiery Path conecta as duas entradas da Rota 112. O pesquisador indica o Monte Chimney e oferece uma Fire Stone após essa etapa. Cinco cenários em português verificam a recompensa. Em uma execução contínua no mGBA, `test_fiery_walk.py` saiu da entrada sul, alcançou o lado norte no passo 46 e voltou ao início no passo 92. A posição inicial foi preparada com Repel e treinadores vencidos.

## Safari Zone de Hoenn e boletim costeiro

**Rota 121.** Use a saída da esquerda no posto. A entrada é gratuita, com 30 Safari Balls e 600 passos compartilhados pelos seis habitats. A casa de descanso faz parte do percurso. Consulte as [tabelas por área](../ENCOUNTERS.md). Nos 11 comedouros, interaja para dobrar a taxa base de encontros na grama do habitat atual por 100 passos. O contador continua em outras áreas e é zerado na saída. A bicicleta é emprestada automaticamente para trilhos e rampas. Use Rock Smash nas pedras do norte para procurar Geodude e do nordeste para procurar Shuckle. A tabela indica a espécie caso ocorra um encontro.

O teste de saída usa Start e a primeira opção do menu. Também simula limite de passos e dois resultados da última bola. Verifica o portão, os contadores e um passo após a saída.

O mGBA percorreu os seis habitats, entrou na casa de descanso e voltou ao posto em 464 comandos contínuos, sem cobrança. Em uma execução separada, um Natu de encontro natural entrou na equipe com 26 bolas restantes. Os testes de retirada, limite de passos e fim das bolas cobriram quatro cenários em cada uma das reservas de Johto e Hoenn.

**Boletim costeiro.** Após a transmissão sobre Dragon’s Den e o resgate de Slateport, fale com o cientista no 2F do Centro Espacial de Mossdeep e o DJ no 5F da Radio Tower de Goldenrod. A resposta correta rende um PP Max uma vez. Dez cenas por idioma verificaram os estados da missão, erro, mochila cheia e recarga após o prêmio. A viagem entre as regiões ainda precisa de teste contínuo.

**Navio na neblina.** Depois do PP Max, fale com o responsável no 3F do farol de Olivine. Se Ampharos ainda estiver doente, entregue o remédio primeiro. Confirme os dois sinais e volte ao cientista no 2F de Mossdeep para receber um Max Elixir. Se a mochila estiver cheia, libere espaço e fale com ele outra vez. Em `test_coast_beacon.py`, dez cenas preparadas por idioma cobrem recusa, tratamento, resgate, repetição, falta de espaço e recarga do save. Veja abaixo o trecho contínuo validado.

## Resgate pela Rota 124

Após os sinais de Ampharos, fale com o marinheiro a oeste do farol. A balsa gratuita leva ao porto de Lilycove. Siga para leste e use Surf na Rota 124 até Mossdeep. Para voltar a Johto, recuse a passagem para Slateport no porto de Lilycove e aceite a próxima oferta.

Em `test_rescue_journey.py`, a partida em frente ao farol já inclui Liga, boletim, tratamento, Surf, repelente e treinadores vencidos. O mGBA percorreu 412 passos sem reposicionamento pelo teste. Confirmou as etapas 2, 3 e 4, um Max Elixir e movimento depois da entrega. A transição de altura em (35,33) bloqueava a praia. O teste `test_olivine_ferry.py` cobre os dois sentidos dessa passagem, a linha de retorno, Slateport, cancelamento e pré-requisitos.

## Transmissor reserva

Após derrotar o administrador da Radio Tower e abrir a válvula Aqua, investigue o transmissor no B3F da base Rocket de Mahogany. Ajuste o receptor no 4F da base Magma de 93,1 para 91,3 MHz. No cais do B2F Aqua, retire o ímã para desligar o sinal. O jogador recebe Magnet uma vez. Foram 26 cenas preparadas em dois idiomas e 15 regressões. O teste `test_transmitter_journey.py` percorreu 2.195 passos em uma execução no mGBA. O jogador saiu do B3F Rocket, cruzou a Rota 42, Ecruteak, as Rotas 38 e 39 e embarcou em Olivine. Passou por Lilycove e Slateport, seguiu pelas Rotas 110, 111 e 112 e usou o teleférico para chegar à base Magma pelo Jagged Pass. Voltou a Slateport, embarcou para Lilycove e usou Surf até a base Aqua. O teste verificou as etapas 0 a 3, um Magnet e movimento após a entrega.

A partida foi preparada com os eventos anteriores concluídos, Surf, repelente, Liga e treinadores vencidos. O teste não reposicionou o jogador durante a missão. Falta repetir com encontros e batalhas.

## Ovo Misterioso

Depois de vencer Silver, aceite o pedido do Sr. Pokémon na Rota 30 e procure Elm em New Bark. Após vencer May em Hoenn, consulte Birch em Littleroot. Volte a Elm com uma vaga na equipe para receber o ovo de Togepi. O estudo é opcional. A equipe cheia permite nova tentativa. As 24 cenas de `test_mystery_egg.py` e 14 regressões incluem persistência após recarregar. O teste `test_egg_study.py` começa antes de falar com o Sr. Pokémon, com Liga e rivais já vencidos, repelente e treinadores de estrada vencidos. Usa as Rotas 30 e 29 e quatro viagens de balsa via Vermilion. Depois da entrega, o jogador percorre o laboratório de Elm até o nascimento. Foram 2.758 passos com o ovo, sem manipular ciclos ou reposicionar o jogador. O teste confere a personalidade, a espécie, uma eclosão e a retomada dos controles. O teste isolado `test_mystery_hatch.py` começou em Elm e levou 2.815 passos. A fase do contador de passos ao receber o ovo pode variar.

## Registro e transmissão da vitória

Com o comboio em Slateport e as vitórias contra Sidney, Phoebe, Glacia, Drake e Wallace, use o terminal ao fundo do Hall da Fama de Hoenn. Após restaurar o sinal, completar Dragon’s Den, o resgate marítimo e a missão do transmissor, procure o DJ no 5F da Radio Tower de Goldenrod para anunciar o título. O registro avança o estado de Hoenn de 17 para 18 e a transmissão para 19.

O percurso da Liga incluiu as cinco batalhas em dupla, o registro e a saída. A equipe de teste recebeu ataque e velocidade elevados para validar o fluxo. Em 24 cenas de `test_league_finale.py`, os testes cobriram pré-requisitos, recusa, repetição e recarga.

### Do Hall da Fama a Goldenrod

Em `test_league_broadcast.py`, o jogador começa no terminal com as cinco vitórias, insígnias, missões anteriores, repelente e treinadores de estrada vencidos. O roteiro usa os controles do jogo para assinar o registro, sair pela Victory Road, descer a cachoeira de Ever Grande e cruzar as Rotas 128, 127, 126 e 124 com Surf. Em Lilycove, recuse Slateport e aceite a balsa para Olivine.

De Olivine, siga pelas Rotas 39 e 38 até Ecruteak. Atravesse as Rotas 37, 36 e 35, use Corte e entre em Goldenrod pelo norte. Suba ao 5F da torre e fale com o DJ. Em 1.449 comandos contínuos, o teste verificou as etapas 17, 18 e 19 e um passo após o anúncio. A parte de Johto também pode ser executada com `test_olivine_broadcast.py`. A travessia com encontros e batalhas ativos continua pendente.

### Pistas do encerramento

Depois do comboio, os assistentes de Elm e Birch orientam o jogador conforme a etapa da campanha, preservando a entrega dos itens iniciais. Durante a missão do transmissor, o DJ antes indicava Mahogany mesmo após a investigação. Agora encaminha ao receptor de 91,3 MHz no 4F Magma e depois ao cais no B2F Aqua. Os testes cobriram 13 cenários por idioma e 12 regressões do encerramento.
