# Balanceamento de Kanto, Johto, Hoenn e regiões futuras

**Plano de design para teste.** Referência local em `afe9d7c3`. As faixas propostas ainda não foram aplicadas às builds. O objetivo é concluir Kanto com os favoritos do jogador, preparar uma equipe competitiva antes do primeiro ginásio de outra região e manter os mesmos Pokémon úteis em até dez regiões. O nível máximo continua 100.

## 1. Diagnóstico da versão atual

| Evidência local | Efeito para o jogador |
|---|---|
| [Equipes de Kanto](CHALLENGE_TEAMS.md) e [cálculo do teto](../games/super-fire-red/src/nuzlocke.c) | Os oito líderes chegam a 18, 28, 36, 44, 52, 60, 68 e 76. A primeira Liga vai de 80 a 92. Com a vitória, a função libera 100 imediatamente. |
| [Equipes no código](../games/super-fire-red/src/data/trainer_parties.h) e [registro dos treinadores](../games/super-fire-red/src/data/trainers.h) | Falkner usa seis Pokémon entre 65 e 67, Clair entre 79 e 81, Roxanne no 85 e Juan no 92. Quem sai de Kanto no 92 pode chegar 25 níveis acima do melhor Pokémon de Falkner. Os golpes padrão de vários líderes precisam de revisão para duplas. |
| [Acesso de Johto](../games/super-fire-red/data/maps/Johto_ReceptionGate/scripts.inc), [Hall de Indigo](../games/super-fire-red/data/maps/PokemonLeague_HallOfFame/scripts.inc) e [etapa 103](ETAPA_103.md) | Johto usa Indigo de novo, condicionado à história e aos oito líderes. Em Hoenn, a vitória contra Wallace antecede o registro no livro de Ever Grande. É preciso distinguir título, revanche e visita ao salão. |
| [Encontros](ENCOUNTERS.md) e [índice de espécies](SPECIES_LOCATIONS.md) | A Route 22 já oferece Mankey a 20% e Marill e Wooper a 10% cada. Na floresta de Viridian, os níveis chegam a 15. Reduzir Brock para 14 isoladamente criaria capturas acima do teto. |
| [Regras dos modos](../README.md) e [experiência de batalha](../games/super-fire-red/src/battle_script_commands.c) | O Exp. Share global dá experiência integral aos participantes e metade às reservas aptas. O Hardcore já acrescenta perdas permanentes, cota por área, Set, restrição da mochila e três curas por Centro. |
| [Resultados históricos](CHALLENGE_BALANCE_TESTS.md) | A bateria antiga usou times reconstruídos e outra versão dos aprendizados. As vitórias instrumentadas da etapa 103 comprovam que eventos avançam. Ainda falta medir dificuldade com recursos obtidos no percurso. |

## 2. Kanto no ritmo de FireRed

O nível abaixo é o maior permitido antes do duelo, não o nível exigido de todos os integrantes. Conservar o laboratório individual no nível 5, as duplas seguintes e os seis integrantes dos líderes na primeira bateria. A [alternativa de reduzir o tamanho dos times](PROPOSTA_BALANCEAMENTO.md) fica como experimento separado. Não alterar tamanho, níveis e IA ao mesmo tempo na comparação.

| Desafio | Teto atual → alvo | Caminho sugerido | O que a luta deve ensinar |
|---|---:|---|---|
| Brock | 18 → 14 | Rival opcional 8–9, floresta 4–9, treinadores 6–11 | Mirar uma ameaça de cada vez. Reservas 9–12 e só um nível 14. Evitar seis atacantes com cobertura contra Grama e Água. |
| Misty | 28 → 21 | Mt. Moon 8–14, rival 17–18, ponte 14–19 | Lidar com velocidade e efeitos de estado. Uma resposta comum deve funcionar sem Pikachu. |
| Surge | 36 → 24 | S.S. Anne 18–22, rival 21–22 | Imunidades e proteção do aliado. O segundo adversário não deve eliminar toda resposta de Terra no primeiro turno. |
| Erika | 44 → 29 | Rock Tunnel 20–25, Celadon 24–28, Rocket 27–29 | Trocar contra sono e resistências. Disponibilizar cura de estado no caminho. |
| Koga e Sabrina | 52 e 60 → 43 para ambos | Torre 28–32, rotas para Fuchsia 31–37, Silph 35–41, Dojo 37–39 | Veneno e pressão de turno em Fuchsia, defesa especial e velocidade em Saffron. A ordem dos dois não muda o teto. |
| Blaine | 68 → 47 | Rotas marítimas e mansão 39–45 | Controlar clima e dano em área. Dar pista do sol antes da luta. |
| Giovanni | 76 → 50 | Viridian 44–48, rival final 48–50 | Combinar imunidades, cobertura e alvos. Evitar Earthquake contra um aliado vulnerável sem proteção. |
| Liga | 80/83/86/89/92 → 54/56/58/60/63 | Victory Road 46–52. Entrar com equipe em torno de 50–54 | Sustentar cinco batalhas com o mesmo grupo. Os tetos posteriores são margens de segurança. Nunca exigir que o jogador saia da Liga para treinar. |

O maior risco é o salto de 29 para 43. Testar tanto a passagem por Silph primeiro quanto a ida direta a Fuchsia. Se um caminho obrigatório deixar a dupla principal mais de quatro níveis abaixo dos primeiros adversários, redistribuir experiência dos treinadores encontrados no caminho e reduzir os níveis dos coadjuvantes. Evitar exigir conteúdo opcional para compensar o salto.

### Normal e Hardcore

- **Normal.** Até Erika, testar duplas com uma função clara e uma fraqueza explorável. Priorizar ataques de poder moderado, cobertura parcial e apenas uma fonte de controle por abertura. Evitar itens de cura em cadeia. A equipe do jogador deve vencer sem Nature perfeita, criação ou EVs escolhidos. Preservar o editor de EVs desde o início.
- **Hardcore.** Mesmos tetos. Antes de aumentar a força adversária, medir a sobrevivência com primeiras capturas válidas. Restringir ajustes de IV ao valor efetivo, mantendo Nature e EV e o Rare Candy de ₽1 sem revenda. A IA pode proteger e trocar, mas precisa basear decisões no que conhece em batalha. Não oferecer uma vitória garantida por escolher um inicial específico.
- **Treinamento adversário.** Preservar a regra de IVs perfeitos dos desafios na primeira bateria. Testar EVs distribuídos de maneira generalista em Kanto e especializados após a Liga. Se o conjunto de seis integrantes plenamente treinados continuar exigindo treinamento competitivo cedo, testar separadamente reduzir os EVs antes de reduzir o número de integrantes. Registrar a diferença para decisão de design.
- **Primeira dupla.** Confirmar que o jogador pode conseguir dois integrantes aptos antes da primeira dupla obrigatória. Com um único sobrevivente, o NPC deve informar a condição e permitir voltar. Verificar que existe ao menos uma oportunidade acessível de recompor o time sem cruzar essa luta.

## 3. Transição e ordem livre das regiões

Após o primeiro título de Kanto, mostrar o próximo teto, abrir a preparação competitiva e oferecer os dois destinos já liberados pelo roteiro. Preservar requisitos locais de transporte, ginásio, resgate e história. A ordem de chegada não fixa a força de uma região para sempre.

| Ordem se o jogador concluir uma região por vez | Tetos dos oito ginásios | Liga |
|---|---|---|
| Primeira após Kanto, Johto ou Hoenn | 65, 67, 69, 71, 73, 75, 77, 79 | 80, 81, 82, 83, 84 |
| Segunda após Kanto | 85, 86, 87, 88, 89, 90, 91, 92 | 93, 94, 95, 96, 97 |
| Ambas registradas | Eventos opcionais 98–100 | Revanches completas em 100 |

### Cálculo proposto

Contar apenas insígnias regionais únicas e vitórias inéditas em salas de Liga válidas para um título extra. A primeira vitória numa sala concede um ponto permanente. O registro oficial continua obrigatório para o título. Uma nova tentativa pode repetir a sala sem ganhar outro ponto.

- Para `b` insígnias extras já conquistadas, entre 0 e 16, usar `G(b) = 2 × min(b, 8) + max(0, b − 8)`.
- Para `s` salas únicas já vencidas nas duas Ligas extras, entre 0 e 10, a base é `63 + G(b) + s`.
- Próximo ginásio com `b < 16` usa `63 + G(b + 1) + s`. Próxima sala inédita usa a base mais 1. O teto geral é o maior entre os próximos desafios válidos e o maior teto já liberado. Até registrar os dois títulos, limitar o resultado a 97. Não permitir a qualificação em mais de uma Liga ao mesmo tempo.
- Se dois desafios estiverem disponíveis e o teto geral superar o alvo de uma sala, elevar o adversário até o teto geral, no máximo 97. A diferença é de no máximo um nível no primeiro ciclo. No interior da Liga, manter a progressão por sala. Uma derrota nunca reduz um teto já liberado.
- Antes de uma vitória inédita, guardar a identidade da região e do desafio. Atualizar uma vez ao confirmar a vitória. Em Indigo, só aplicar o perfil de Johto se as condições de Johto forem atendidas e o jogador tiver escolhido essa disputa. A revanche comum de Kanto permanece opcional em 100 e não dá pontos nem abre novos tetos.
- Depois de registrar ambos os títulos, liberar 100. Contratos, capturas, trocas e revanches não alteram o contador. Não calcular dificuldade pelo membro mais forte da equipe. Isso impediria formar uma equipe alternativa sem manipular o PC.

**Exemplos de regressão.** Com quatro insígnias de cada região e nenhuma sala vencida, a base é 79 e a nona insígnia vale 80. Se as 16 vierem antes de qualquer Liga, a base é 87 e as dez salas levam a 97. Aguardar a assinatura do livro de Hoenn não permite repetir Wallace para ganhar níveis. Testar perda, gravação e reinício entre esses eventos.

### Equipes e papéis em duplas

| Região | Ideias de abertura para os líderes, em ordem local |
|---|---|
| Johto | Falkner ensina velocidade e cobertura aérea. Bugsy usa suporte e pressão física. Whitney combina resistência e recuperação. Morty ameaça com status e imunidades. Chuck exige leitura de proteção. Jasmine une resistência e cobertura de Terra. Pryce combina gelo e controle de velocidade. Clair usa cobertura mista e reserva defensiva. |
| Hoenn | Roxanne ensina resistência e proteção contra Água. Brawly alterna pressão e apoio. Wattson controla a ordem de ação. Flannery usa sol. Norman testa o ritmo de ataques e proteção. Winona combina imunidade a Terra e velocidade. Tate e Liza exigem atenção aos dois alvos. Juan controla chuva e resistência. |

Cada time deve ter seis integrantes com função identificada, uma segunda abertura viável e pelo menos duas respostas disponíveis ao jogador sem lendários. Usar o elenco 1–386 e filtrar golpes, habilidades e itens pela implementação real. Exemplos para protótipo são Mantine ao lado de um atacante imune a Terra em Falkner, um parceiro com Protect quando o outro usa golpe de área, e uma resposta a Água que não elimine toda opção de contra-ataque em Roxanne. Validar as duplas com as quatro posições de alvo. Na Liga, manter o tema do especialista e revisar a [origem das estratégias](E4_CHAMPIONS.md).

## 4. Espécies, experiência e recuperação de reservas

1. **Antes de Brock.** Preservar os pesos das tabelas na primeira rodada. Baixar a Route 22 para 3–8 e Viridian Forest para 4–9. Manter opções de Lutador, Água e Grama em áreas distintas. Para cada inicial, verificar que as espécies realmente têm um golpe útil no nível disponível. Não presumir acesso a TM futura, evolução por item ou repelente.
2. **Rotas seguintes.** Medir separadamente a primeira passagem, o retorno após obter Surf e cada vara. Em Kanto, manter encontros comuns entre 60% e 85% do teto local, arredondados e ajustados à evolução. Após Kanto, usar de três a oito níveis abaixo do próximo desafio para reservas locais. Garantir ao menos duas famílias por função importante em áreas diferentes. Conservar raridades e eventos próprios das três regiões.
3. **386 espécies.** Gerar uma relação por espécie com região, mapa, método, chance, requisitos e nível mínimo. Testar acesso às 386 no Normal com Randomizer desligado, sem tornar lendários, raids ou a Pokédex completa condições de vitória. No Hardcore conferir as cotas por seção, incluindo grama, água e pesca compartilhadas. Uma espécie de 1% nunca conta como resposta obrigatória.
4. **Exp. Share.** Manter a entrega após o Parcel. Comparar ligado e desligado. Registrar experiência recebida e desperdiçada no teto por participante e reserva. Recalibrar primeiro treinadores obrigatórios e só depois os multiplicadores. Experiência excedente não pode ficar acumulada na creche ou retornar ao trocar de região.
5. **Iniciais e reservas.** Preservar o presente regional e a oportunidade de evoluir. Oferecer treino opcional até três níveis abaixo do teto, apresentando cada evolução e cada oportunidade de aprender golpe. Nunca reescrever uma equipe de forma automática. Permitir cancelar e retomar sem perder golpes ou criar itens. Respeitar mortes e elegibilidade no Hardcore.
6. **Alphas, hordas e lendários.** A [raid lendária](RAIDS_HORDAS_ALPHA.md) hoje oferece nível 85 após Kanto. Com a nova curva, testar `min(85, teto atual)` na geração da raid e exibir o nível real antes de aceitar. Validar também presentes, estáticos e roamers. Quando o evento exigir nível superior, sinalizar o requisito antes de consumir a cota da área. Manter multiplicadores, chances e IVs na primeira bateria para isolar o impacto da curva.
7. **Randomizer.** Exigir permuta estável por save, filtrada por estágio evolutivo, força, disponibilidade de golpes e função. Em duplas, verificar parceiros e riscos de dano aliado após a substituição. Validar pelo menos uma solução sem compra rara para o primeiro ginásio em cada semente de teste.

## 5. Economia e preparação competitiva

| Momento | Proposta | Como verificar |
|---|---|---|
| Pallet a Pewter | Usar os recursos de abertura e os treinadores do trajeto. | Simular 5 Poké Balls, 3 Poções e 1 Antídoto pelos preços reais. Descontar itens gratuitos que atendam à cesta. Não exigir venda, cassino ou revanche. |
| Cerulean a Celadon | Manter as 50 TMs reutilizáveis em Celadon. Oferecer uma cobertura básica acessível antes de Silph. | Comparar saldo de quem compra a primeira TM útil com quem guarda dinheiro. Medir o impacto do estoque completo nas lutas seguintes. |
| Safari e Liga | Reservar ₽500 para a primeira sessão de Kanto. Antes da Liga informar regras, limite e preço da cesta de cura. | Calcular se as batalhas obrigatórias e itens garantidos cobrem a travessia sem cassino, revanches ou venda de TM. No Hardcore não exigir usar a mochila em combate. |
| Primeira viagem | Primeira orientação e treino de EV de seis membros sem custo, sem distribuir consumíveis. Ensinar EVs, IVs, Nature, itens equipados, ordem de ação e dano ao aliado. | Para EVs, objetivo de até 30 minutos por equipe e 5 minutos por substituto. Rodar offline sem relógio real. Sem curar mortos nem consumir o limite de Centros ao explicar mecânicas. |
| Pós-jogo | Contratos de Alpha e raid dão opção de treinamento. Uma sessão extra pode custar ₽5.000 como serviço de treino de EV, sem entregar itens. | Medir ganho líquido por minuto, consumo de recursos e recompensas duplicadas. Seis sessões de ₽5.000 equivalem a ₽30.000. Nenhuma sessão paga é obrigatória para avançar. |

### Preparação, criação e recompensas

As regras desta seção prevalecem sobre alternativas anteriores do [plano de preparação](PROPOSTA_BALANCEAMENTO.md). Valem igualmente em Normal e Hardcore. A primeira equipe deve poder vencer sem criação perfeita ou consumíveis novos. Para EVs, testar sessões de 84 pontos, máximo de 252 por atributo e 510 no total. Ensinar 252/252/4 e preservar a opção de zero em Ataque ou Velocidade.

- **Consumíveis novos exclusivamente por drop de raid.** Incluir mentas, tampas e quaisquer outros consumíveis novos apenas na tabela de vitória de raids. Excluir lojas, inclusive Celadon após a Liga, brindes, contratos, tutoriais, criação de itens e recompensas de Alpha fora de raid. Contratos podem indicar onde enfrentar uma raid. O serviço de EV não distribui itens. Não cobrar um consumível para entrar na atividade que o fornece. Verificar que cancelar, perder ou recarregar não duplica o prêmio.
- **IV natural** é o valor de origem ou herdado, usado na reprodução e na classificação de perfeição genética. O juiz mostra os seis valores originais. Preservá-los no PC, nas trocas e ao evoluir. Nenhum editor, tampa ou serviço grava 31 nesses campos. Auditar também o editor Hardcore antes de liberar a mudança.
- **IV efetivo** é o valor usado no cálculo de atributos em combate. Uma tampa marca o atributo treinado, mantendo seu IV natural intacto. Mostrar, por exemplo, “Velocidade 8 · treinada 31”. Confirmar antes de consumir, recusar uso redundante e permitir preservar zero. Não contar marcas de treinamento em herança, medalha de 6×31 natural ou seleção automática de pais. Se o editor permitir simulação, descartar as alterações ao sair e impedir que substituam o consumo de tampas.
- **Piso de uma hora ativa por filhote 6×31 natural.** Mesmo com dois pais de seis IVs naturais perfeitos, cada filhote perfeito criado exige ao menos 3.600 segundos ativos próprios. Proposta de implementação com uma fila única de criação por save. Vincular o progresso a um ovo, pausar em menus, inatividade, suspensão e jogo fechado. Contar exploração com deslocamento real e batalhas com decisões. Não creditar tempo de relógio do sistema, nem multiplicar por ovos simultâneos. Persistir a contagem sem conceder crédito retroativo. Aceleração externa de emulador não é controlável pela ROM, portanto medir em tempo de jogo a 1× e declarar esse limite.
- **Validação.** Com pais ideais e herança perfeita controlada, testar 3.599 segundos, 3.600 e dois filhotes antes de 7.200. Adiar a eclosão perfeita até o piso sem degradar IVs ou atrasar ovos comuns. Atingir o piso permite a eclosão e não garante o resultado genético. Testar pais com seis tampas e IVs naturais baixos, mudança de pais, recarga e depósito. Conferir que o filho herda somente valores naturais elegíveis e que a fila não transfere crédito entre ovos. Registrar os tempos em GBA e PC.

Verificar o dinheiro inicial, bolsas de treinadores, preços, revenda e itens encontrados, em vez de estimar renda apenas pelo nível. Reduzir níveis também pode reduzir prêmios. Corrigir primeiro a renda garantida ou a oferta de itens básicos. Rastrear o saldo após cada compra, inclusive nos Centros e nas lojas de acesso antecipado. Testar o Rare Candy de ₽1 no Hardcore com mochila cheia, compra máxima, tentativa de revenda e uso no teto. Não vender chaves de história de forma a pular missões.

## 6. Nove ou dez regiões com limite 100

**Decisão proposta.** Kanto, Johto e Hoenn compõem a progressão permanente até 100. A partir da quarta região, cada campanha usa uma equipe de batalha temporariamente ajustada à fase local. Uma nona ou décima região não exige modificar o nível permanente nem recalcular os tetos das três primeiras. O acesso às novas campanhas competitivas depende dos três títulos iniciais. Rotas turísticas opcionais podem abrir antes, sem conceder recompensas competitivas antecipadas.

| Etapa regional | Nível efetivo sugerido em duelos oficiais | Progressão local |
|---|---:|---|
| Introdução e primeiras duplas | 50 | Equipe livre e tutorial da regra local |
| Ginásios 1 a 4 | 50 | Aprender clima, terreno, ordem de ação e troca |
| Ginásios 5 a 8 | 55 | Estratégias combinadas, adaptações e dupla de reserva |
| Liga e campeão | 60 | Cinco lutas em sequência, com aviso das regras |
| Revanche e desafios abertos | 100 | Elenco completo, contratos, torneios e opções de regras |

Os dois lados recebem o mesmo nível efetivo no duelo oficial. Manter espécies, golpes, IVs, EVs, Nature, habilidade, Alpha e itens de cada participante. Recalcular atributos e preservar a fração de HP sem recuperar um desmaiado. Ao sair, aplicar à equipe real apenas o resultado permitido, incluindo PP, status, itens consumidos, dano e perda permanente. Não copiar valores temporários para o save. Proibir captura na instância temporária. Batalhas selvagens continuam no sistema real, com níveis explicitados. Não conceder experiência por simulação. Impedir que a troca de equipe, a reconexão ou uma derrota apaguem consequências.

Uma região nova declara identificador estável, pré-requisitos, marcos, variantes de treinadores, tabelas de encontros, recompensas e perfil de batalha. Não derivar IDs da posição na lista. Para dez regiões com oito insígnias cada, um conjunto de 80 bits usa 10 bytes. Mais dez títulos usam 2 bytes. Isso representa apenas os indicadores mínimos. Orçar separadamente flags narrativas, minijogos, cotas de captura, curas de Centros e histórico de desafios. Medir ROM, EWRAM, IWRAM, blocos do save e tempo de carregamento antes de reservar espaço. Verificar o índice composto de região e área para não reutilizar indevidamente cotas do Hardcore.

A progressão após 100 vem de oportunidades novas. Cada região acrescenta espécies locais quando houver dados e arte homologados, uma mecânica regional opcional de exploração, um torneio e recompensas de preparação. Manter a campanha jogável com o elenco atual até a ampliação efetiva do catálogo. Evitar multiplicadores cumulativos de dano, HP ou dinheiro por região. A simples visita não deve desvalorizar as equipes anteriores.

## 7. Ordem de implementação e critérios de aceite

| Ordem | Trabalho | Verificação mínima |
|---|---|---|
| 1 | Registrar a base com ROM, executável, idioma, modo, inicial, semente e equipe. | Confrontar os níveis declarados nos dados com os níveis vistos no jogo. Registrar divergências antes de comparar versões. |
| 2 | Implementar cálculo único de teto e progressão regional. | Cobrir todas as ordens de Koga e Sabrina, Johto primeiro, Hoenn primeiro e alternância. Repetir salas, salvar, perder e recarregar. Nenhum teto regride, nenhum ponto duplica. |
| 3 | Ajustar em conjunto rotas, treinadores, recompensas e evoluções de Kanto. | Cada inicial chega a Brock com dupla viável. O caminho obrigatório mantém o saldo mínimo e a possibilidade de concluir a Liga sem buscar EXP entre salas. |
| 4 | Liberar preparação e ajustar pilotos, líderes, vilões e Ligas extras. | Auditar ataques por nível, habilidades reais, alvos, imunidades, itens obtidos e ordem de ação. Não usar time reforçado como prova de dificuldade. |
| 5 | Ajustar catálogo de encontros, cotas e economia. | 386 espécies no catálogo do Normal, 100% por tabela de método, nenhuma chave de enredo comprável por engano e nenhum benefício infinito com revenda. |
| 6 | Homologar em GBA, Windows e Linux. | Comparar resultados por caso e plataforma. Medir tempo de treino, derrotas, pontos de bloqueio, transições, uso de Centros e orçamento de memória. |
| 7 | Prototipar uma quarta região antes de replicar até dez. | Confirmar restauração de HP, itens, PP e perdas, isolamento dos eventos e compatibilidade dos registros locais. Simular dez conjuntos de IDs sem colisão. |

### Baterias reproduzíveis

A partir de [scripts](../games/super-fire-red/scripts/), revisar as premissas de `audit_balance.py`, `challenge_planner.py`, `test_encounters.py`, `test_hardcore.py` e `test_early_move_balance.py`. Recalibrar as referências antigas antes de usar seus resultados. Reaproveitar `test_gym_records.py`, `test_johto_leader_battles.py`, `test_hoenn_gym_battles.py`, `test_hoenn_league_battles.py` e `test_league_finale.py` para regressão dos gatilhos.

- **Teste pontual por desafio.** Três iniciais × dois modos × dez sementes fixas formam 60 casos por marco. No Normal comparar favoritos sem editor com equipe preparada. No Hardcore usar as primeiras capturas elegíveis e histórico de perdas. Registrar derrotas reais da simulação, sem escolher somente a melhor execução. Contabilizar separadamente seis cenários de ordem, com e sem Randomizer. Publicar o número de tentativas e o número de equipes distintas.
- **Métricas de ajuste.** Medir nível mediano da dupla, diferença para o adversário, turnos, perdas, saldo, tempo e frequência de troca. Se um inicial tiver mais de 15 pontos percentuais de diferença na taxa de vitória em relação aos demais, ampliar a amostra antes de ajustar cobertura. Se um desafio depender de uma única espécie rara, criar uma segunda resposta comum. A taxa do bot descreve o bot. Avaliar a dificuldade percebida com jogadores.
- **Percurso contínuo de homologação.** Manter no backlog da fase de balanceamento. Rodar seis saves independentes com Randomizer desligado, um por inicial e modo. Tentar as duas ordens regionais e uma intercalada por modo. Partir de Pallet no mesmo save até as três conclusões sem teleportes de teste, edição de inventário, cura artificial ou alteração de RNG. No Hardcore anotar o fim legítimo de tentativa e iniciar outra, sem apagar o resultado. Repetir depois com sementes de Randomizer publicadas.
- **Condição de conclusão.** Nenhum bloqueio confirmado de história, nenhuma perda de progressão em recarga, custos obrigatórios cobertos e ao menos um percurso completo por combinação de inicial e modo. Anexar hashes, gravações e limitações. Até lá, manter o módulo como planejamento e separar aprovação de geografia da aprovação de balanceamento.
