# Validação da campanha de Pokémon G World

Os três testes são independentes. A passagem da Liga de Kanto às duas expansões no mesmo save ainda não foi validada.

| Percurso | Resultado e limites |
|---|---|
| Jogo novo até a encomenda de Oak | Em `test_pallet_parcel.py`, o mGBA executa 74.462 quadros de botões na ROM de produção sem escrever na memória. O roteiro escolhe Squirtle, perde para o rival, volta para casa após derrotas na Rota 1, alcança Viridian, usa o Centro, retira a encomenda e volta ao laboratório. O teste verifica posição final, tamanho da equipe e desbloqueios da Pokédex e do Exp. Share. |
| Vermilion até a Rota 30 | `test_johto_departure.py` percorre 278 comandos, recebe Chikorita, vence Silver e dez encontros selvagens e aceita o estudo do Sr. Pokémon. |
| Vermilion até Rustboro | `test_hoenn_arrival.py` percorre 496 comandos, recebe Treecko, salva Birch, vence May e chega à recepção da Devon. Foram seis batalhas de treinador e doze selvagens. |

Os dois testes regionais preparam a vitória na Liga de Kanto e dois Pokémon de nível 100 com atributos elevados. Usam encontros ativos e não marcam previamente os adversários locais como derrotados. Avaliam o avanço dos eventos. A dificuldade com uma equipe comum permanece em aberto.

Para reproduzir o início de Kanto, use Linux com Python 3.10+, GCC, libmgba, libpng e arm-none-eabi-nm. Passe o diretório que contém a ROM e o ELF da mesma build e uma pasta para a captura final. A gravação depende da temporização da ROM. Se falhar, confira a imagem e as mudanças de eventos antes de concluir que existe um bloqueio.

```sh
python3 games/super-fire-red/scripts/test_pallet_parcel.py /tmp/build /tmp/parcel
```

## Histórico de testes assistidos da v0.3.1-dev

**A expansão exige um novo jogo.** Saves e estados de emulador de versões anteriores são incompatíveis. Guarde os arquivos antigos separadamente e escolha **NEW GAME**.

**Resultado: os marcos testados passaram em cenários assistidos. Uma campanha normal completa e uma tentativa Hardcore completa ainda não estão homologadas.**

Auditoria de 21/10/2026, ROM de referência SHA-256 `d880845011b29532abf333cc082da02b20eee97cf9f7767fe5fd61acf3b55cf8`. Foram aprovados **114 checkpoints**: 30 de eventos da história, 81 na sequência de líderes/Liga/Sevii/opcionais/Torre e três confrontos adicionais do rival. Não foi exigida a captura dos 386, conforme a escolha do usuário.

Os resultados estruturados estão em [games/super-fire-red/hack-data/campaign_tests.json](../games/super-fire-red/hack-data/campaign_tests.json); logs nativos: [história](../games/super-fire-red/hack-data/campaign_logs/story.log), [campanha/pós-jogo](../games/super-fire-red/hack-data/campaign_logs/campaign.log), [rival](../games/super-fire-red/hack-data/campaign_logs/rivals.log).

## O que o teste demonstra

Os scripts conseguem entregar recompensas, iniciar e encerrar batalhas, gravar insígnias e flags, chegar ao Hall da Fama, terminar os créditos, liberar os principais marcos do pós-jogo e continuar a partir do save. As batalhas desta suíte foram concluídas; não ficaram apenas na seleção de golpes ou em alguns turnos.

| Grupo | Execução e resultado |
|---|---|
| Eventos de história | Parcel/Oak, Nacional e EXP global; Bill e SS Ticket; Cut/Fly/Surf/Strength/Rock Smash/Waterfall; Tea e guarda; Rocket Hideout, Lift Key e Silph Scope; Marowak, grunts e Fuji/Poké Flute; Card Key, Giovanni da Silph/Master Ball e Secret Key. 30 checkpoints aprovados. Flash tem fonte de obtenção verificada estaticamente, sem testar a entrega condicional por dez capturas nesta suíte. |
| Oito líderes | Batalhas encerradas e insígnias/recompensas recebidas pelos scripts. O save com oito insígnias foi recarregado em outra instância. |
| Primeira Liga | Lorelei, Bruno, Agatha, Lance e Campeão vencidos; cena do Hall da Fama, gravação e créditos até seu encerramento. |
| Sevii | Introdução, Lostelle/Meteorite, retorno com Bill, pedido e entrega da Ruby, Rainbow Pass, Icefall Cave, Sapphire roubada, dois Admins/Gideon e entrega a Celio. |
| Liberação do pós-jogo | `FLAG_SYS_CAN_LINK_WITH_RS` e remoção do guarda de Cerulean Cave confirmadas após Celio; permaneciam desativadas no primeiro Hall da Fama. |
| Revanche | Cinco lutas concluídas, segundo Hall da Fama, créditos e recarga em outra instância. |
| Opcionais | Mewtwo capturado e registrado no PC, Selphy resgatada, recompensa do Memorial e ativação dos sete interruptores de Tanoby. Não foi percorrida a solução física do labirinto ou dos blocos. |
| Torre | Simples, duplas, Knockout e misto: oito andares registrados em cada modalidade, prêmio recebido e tempo registrado. A modalidade selecionada também é conferida, evitando repetir o mesmo curso por engano. |
| Rival | S.S. Anne, Silph e Route 22 tardio: batalhas e cenas posteriores encerradas em cenários separados, com a variante do inicial padrão da fixture. |

A etapa de líderes/pós-jogo carregou o save produzido pelos 30 eventos da história. Na passagem final não foram montados saves independentes com apenas uma insígnia ou missão já concluída para aprovar cada chefe. Os confrontos adicionais do rival são cenários separados.

## Assistência usada e limites

As fixtures rodam na biblioteca nativa do mGBA, em cópias descartáveis dos fontes da build. A ROM pública não foi alterada.

- O início é preparado após o recebimento do inicial e o primeiro duelo; título, escolha e caminhada inicial não são refeitos.
- O teste usa o **modo Normal**, posiciona o jogador por warp e inicia diretamente scripts reais. Isso **pula barreiras de acesso, trajetos e parte da ordem natural**. Por exemplo, não certifica os caminhos com HMs, acesso por senhas, labirintos, placas de gelo ou movimentação dos blocos de Tanoby.
- A equipe inicial fornecida tem seis Mewtwo no nível 100; sua disponibilidade antes da Liga não é legítima. Antes dos cursos da Torre, a fixture fornece Mewtwo, Rayquaza, Metagross, Kyogre, Tyranitar e Snorlax no 100, com IVs/EVs e itens preparados. Há cura nos deslocamentos. Portanto, **não testa treinamento, economia, dificuldade ou sobrevivência com recursos reais**.
- Master Balls para os cenários selvagens e Lemonade do Memorial são fornecidas. As demais recompensas listadas na etapa de história são obtidas pelos scripts e conferidas no save.
- As escolhas do jogador são respostas automáticas ao controlador de batalha. Dano, adversários, IA inimiga, resultados e recompensas permanecem no motor nativo. Não há vitória ou insígnia forçada no fim de uma batalha.
- Animações de golpes são desligadas pela opção do jogo. O reset ao fim dos créditos é interceptado para coletar evidência; o save é recarregado em uma nova instância usando as funções nativas de continuar a partida.
- A ativação de switches e a invocação de scripts não provam que uma pessoa consiga alcançá-los na ordem correta sem a assistência.

Uma tentativa exploratória com a equipe automática perdeu no oitavo andar da Torre de duplas (`B_OUTCOME_LOST`). Foi uma derrota da automação, não um travamento confirmado. A estratégia foi ajustada e a execução final encadeada foi refeita. Essa aprovação não mede chance de vitória de um jogador.

**Conclusão de alcance:** o fluxo dos eventos e das gravações testadas funciona sob essas condições; a possibilidade de zerar uma partida normal ou Hardcore sem assistência permanece uma validação diferente e pendente. Pedidos repetíveis de Selphy, minigames, ilhas de evento por ticket e todas as variações de iniciais não foram integralmente percorridos.

## Conferência estática de acesso

Comparação com a revisão fixa do pret usada como base:

- **425 mapas:** layouts atribuídos, conexões, warps, eventos de coordenadas/background e objetos antigos preservados.
- **732 arquivos de layouts** preservados, incluindo blocos dos mapas.
- **1.294 warps:** destinos, índices e limites conferidos.
- Cientistas adicionados: sem ocupar warps/objetos antigos, em piso livre; a conectividade do piso dos Centros desde a entrada não perdeu tiles além da posição do próprio NPC.
- Fontes de obtenção dos itens críticos identificadas; guarda de Liga antes da consulta à Nacional em Celio; Sapphire ligada à liberação da rede, caverna e seleção da revanche.

Isso reduz o risco de regressão estrutural, mas não executa todas as condições de portas ou resolve puzzles. Detalhes dos nove checks em [games/super-fire-red/hack-data/campaign_tests.json](../games/super-fire-red/hack-data/campaign_tests.json).

## Estado final persistido

Além dos retornos dos scripts, foram lidos os Flash saves gerados pelo teste, validando setores e checksums. **111 snapshots** foram conferidos; nenhum save do jogador foi aberto ou alterado.

| Marco | Estado no save final |
|---|---|
| Insígnias | 8 |
| Hall da Fama | 2 entradas |
| Rede de Celio e guarda da caverna | Concluída / removido |
| Mewtwo | Capturado; Pokémon no PC com checksum válido |
| Tanoby | Liberado |
| Torre simples | 8 andares; prêmio e tempo registrados |
| Torre duplas | 8 andares; prêmio e tempo registrados |
| Torre Knockout | 8 andares; prêmio e tempo registrados |
| Torre misto | 8 andares; prêmio e tempo registrados |
| Treinadores Rocket verificados na história | Flags de derrota persistidas |

Os itens de história preservados incluem SS Ticket, Poké Flute, Silph Scope, Lift Key, Card Key, Secret Key, Master Ball e HMs 01/02/03/04/06/07. Parcel e Gold Teeth foram consumidos pelas entregas. O save ao final do pós-jogo voltou ao campo em uma nova instância.

## Repetir

No Ubuntu/WSL, depois do setup e da compilação, com GCC, libmGBA e libpng:

```sh
python3 games/super-fire-red/scripts/run_campaign_validation.py
```

O runner executa eventos da história, carrega seu save na sequência assistida, testa os rivais e audita os mapas/saves. Pode levar vários minutos. Os logs e ROMs/saves descartáveis ficam em `games/super-fire-red/output/tests/`; não devem ser usados como progresso legítimo do jogador. Qualquer falha retorna código diferente de zero. `--collect-only` apenas confere e reúne resultados já completos para o SHA atual.

O [checklist](TEST_CHECKLIST.md) mantém abertos os percursos e condições ainda não homologados. Esta auditoria adicionou testes e documentação; não gerou uma nova versão do jogo.

## Etapa 78 — Save real na Floresta de Viridian

Na build de produção com os insetos, execute em games/super-fire-red/scripts com mGBA e o ELF correspondente.

```sh
python3 -B test_pallet_parcel.py /tmp/all65 /tmp/replay78 --forest
```

PASS em 93.326 quadros desde o início e 1.780 após reiniciar. Somente botões, sem teleporte. Na floresta (39,56), o teste descarta o estado do emulador e abre o save nativo. Compara posição, personalidade e treinador de cada integrante na ordem original e verifica Pokédex e Exp. Share.

Na continuação manual da partida de Pallet, Squirtle caiu contra Shroomish, Wurmple assumiu e a equipe chegou a (11,26). A derrota contra Caterpie devolveu o jogador ao Centro de Viridian, onde salvamos novamente. Esse trecho posterior ao Continue não faz parte do teste automatizado. A travessia até Pewter em test_viridian_road.py passou com 246 movimentos, Repel e treinadores já vencidos em outro cenário. Falta vencer o caminho na campanha e alcançar Johto e Hoenn no mesmo save.

## Etapa 79 — Pallet até Pewter no mesmo save

O save nativo de Viridian da etapa 78 continuou em modo Normal com encontros e treinadores ativos. Após perder para Sammy, capturamos Weedle e Caterpie e voltamos à luta. A segunda derrota devolveu a equipe ao Centro de Viridian. O atalho R do editor de EVs abriu a Ajuda. A correção 0b808cd6 reserva os botões de ombro enquanto o editor está aberto. Reiniciamos com o mesmo save do Centro e treinamos Ataque e Velocidade pela interface. R marcou 252 e voltou a abrir a Ajuda fora do editor.

A terceira tentativa venceu Sammy e passou pelo portão norte e pela Rota 2 até o Centro de Pewter. Cinco integrantes, posição (7,4), grupo 6, mapa 5. Nenhum teleporte ou edição do save. Uma repetição de 46.304 quadros a partir do checkpoint privado após a segunda derrota gerou o mesmo arquivo nativo de Pewter byte a byte. O Continue após reiniciar voltou ao Centro.

Em games/super-fire-red/scripts com a build 0b808cd6, o ELF correspondente e o checkpoint local específico, execute:

```sh
python3 -B test_pewter_continue.py /tmp/all65 /host/output/center79.sav
```

O replay cobre a terceira tentativa a partir do Centro de Viridian. As duas primeiras foram conduzidas separadamente na mesma partida. O save local para continuar é output/pewter79.sav. Brock, o restante de Kanto e as duas expansões permanecem pendentes nesta partida.

## Etapa 80 — Brock e Mt. Moon

Mesmo save de Pallet no modo Normal, na build GBA da etapa 79. Derrotamos Liam, capturamos Bellsprout na Rota 2, treinamos com encontros selvagens e usamos o editor de EVs de Pewter. A quinta tentativa contra Brock começou com Wartortle e Butterfree no nível 18. A vitória registrou a primeira insígnia. A equipe tinha também Bellsprout, Pidgeotto, Dustox e Beedrill.

Seguimos pela Rota 3, salvamos no Centro da Rota 4 e derrotamos o Rocket em Mt. Moon B2F. O teste foi pausado no caminho de volta após recuperar a equipe, numa batalha em Mt. Moon 1F. O checkpoint nativo output/route480.sav é anterior à caverna. O estado local de emulação em /tmp/run80 requer a mesma ROM. Miguel, fóssil e Cerulean seguem pendentes. Nenhum teleporte ou edição do save.

Uma cópia do save com a insígnia no ginásio foi importada no PC para testar gravação e reinício. Esses testes separados não provam que a campanha foi percorrida no port.

## Etapa 85 — De Mt. Moon a Cerulean na partida de Pallet

A partida da etapa 80 foi retomada no mGBA com a ROM original dessa sessão (build da etapa 79, SHA-256 `78fef680186c75732f37b04bf72b0e574e6ae6426b643be9d737903b9a2d4cb0`). Usamos apenas botões, sem editar o save, injetar recursos ou deslocar o jogador por comandos. Encontros selvagens e batalhas permaneceram ativos.

Vencemos o treinador de Onix e Geodude no 1F e descemos ao B2F. Miguel venceu a primeira tentativa. Depois do retorno automático ao Centro Pokémon pelo próprio jogo, atravessamos a caverna de novo, vencemos Miguel e escolhemos o Helix Fossil. Saímos pela escada leste e percorremos a Rota 4 até Cerulean.

O quadro 615790 registra a chegada. O menu de salvamento mostrou uma insígnia e 14 espécies na Pokédex. O arquivo local `output/campaign85/native-save.sav` foi gravado pelo jogo e reaberto em uma instância nova, sem carregar estado de emulador. A posição lida após CONTINUE confirmou o mapa (3, 3) e as coordenadas (2, 20). SHA-256 do save `828bfbd2c7162930e9723dc5a118910b6f182558d8d9bc65d5b33b3979cebf19`.

O próximo trecho começa em Cerulean. Misty, o restante da campanha e o percurso equivalente em builds mais recentes continuam pendentes.

Uma cópia do save de Cerulean foi importada pelos executáveis Windows e Linux da etapa 85. Nos dois, o teste de gravação e reabertura retornou ao mapa (3, 3). Essa conferência cobre este save específico. Não estabelece compatibilidade geral entre versões.
