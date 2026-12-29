# Histórico de versões

## Etapa 99 · Notícias de duas regiões

O programa de Goldenrod encerra as investigações de Olivine, Meteor Falls, New Mauville e Câmara Selada após as duas Ligas e os relatórios regionais. Os cientistas no segundo andar dos Centros de Hoenn e no lobby de Ecruteak orientam o jogador. O Mt. Silver ganhou um recado para a rádio. A sinalização de Goldenrod deixou de indicar o piso anterior no quinto e no sexto andar. Veja [percursos, estados e interações](REGIONAL_EVENTS.md).


## Etapa 98 · Cem mapas regionais

National Park e concurso, porto e navio de Olivine, Mt. Silver, travessias de Kanto, cavernas, navio abandonado, andares de serviços e mergulhos em Hoenn. [Detalhes e limites](GEOGRAPHY.md).

## Etapa 97 · Líderes e Ligas regionais

As 16 vitórias em dupla contam como insígnias nos scripts. Juan ocupa o ginásio de Sootopolis e Wallace continua na Liga. O livro de Hoenn exige os oito líderes, o comboio e a Liga. A transmissão final de Goldenrod verifica os oito líderes de Johto. Os computadores do laboratório de Elm indicam pendências sem interromper os relatórios. O guia de Johto liga a recepção ao Planalto Índigo após Kanto, Silver e os oito líderes.

A auditoria encontrou dois acessos bloqueados por NPCs. Ambos foram liberados. Veja [geografia](GEOGRAPHY.md), [Johto](JOHTO_STORY_AUDIT.md) e [Hoenn](HOENN_STORY_AUDIT.md). As equipes são provisórias. A campanha contínua permanece na [issue 25](https://github.com/matheus013/pokemon-g-world/issues/25).


## Pokémon G World · etapa 87 em desenvolvimento

- O [pacote local Merrp](MERRP.md) fornece seis quadros de 32×32 para cada uma das 386 espécies, incluindo as que já tinham folhas de 16×16. O perfil leste espelha o oeste.
- Cinco personagens receberam novas poses mantendo as cores de FireRed. A grama alta, as setas e os ícones de HM foram atualizados.
- O registro do esconderijo Magma oferece o Emblema Magma. O diário do terceiro andar da Mansão Pokémon oferece o Mapa Antigo após a Liga.
- O acompanhante reage ao solo, à Rota 112 e a Ever Grande em português e inglês.

## Etapa 86

- De frente para o acompanhante parado, segure B e aperte A para ver a reação. NPCs, placas e ações do cenário têm prioridade. A continua acionando o cumprimento habitual.
- O renderizador aceita folhas registradas com três poses de 16×16 ou 32×32. A cobertura artística permanece em 120 espécies com poses de 16×16.

## Etapa 85

- Pidgey, Pidgeotto, Pidgeot, Spearow e Fearow fazem uma curva mais aberta ao seguir o jogador para o norte. A borda do telhado deixa de esconder a ave durante a manobra.
- O marinheiro de Olivine indica o Hall de Hoenn quando os dois relatórios estão prontos e recorda a homenagem escolhida.

## Etapa 84

- A recepção da Radio Tower indica o DJ no quinto andar. Após a transmissão, o DJ orienta a entrega dos relatórios de Johto e Hoenn.
- Spearow e Fearow passam a virar em momentos diferentes e seguem arcos de voo próprios.
- Os [times dos desafios](CHALLENGE_TEAMS.md) e os [guias detalhados](INDEX.md) ficam em docs. O emulador passou para um repositório independente.

### Política de versões

A partir da próxima publicação, as tags seguem o formato `gworld-vX.Y.Z`. O GitHub mantém as cinco releases publicadas mais recentes dessa linha, incluindo prévias. Rascunhos, tags Git e versões históricas ficam fora da limpeza. A [v0.6.0](https://github.com/matheus013/pokemon-g-world/releases/tag/v0.6.0) permanece disponível em caráter permanente.

## v0.6.0 · encerramento da série 0.6

**Inicie um novo jogo.** A versão inclui a etapa 83. A campanha contínua foi verificada até Mt. Moon. A conclusão das três regiões num único save continua pendente.

- Epílogo conjunto de Johto e Hoenn, pistas na Radio Tower e puzzle de acompanhante na Devon.
- Contratos repetíveis de Alphas e raids, hordas e combates opcionais.
- Sprites direcionais para 120 das 386 espécies, incluindo Surskit e Masquerain.
- A ROM de 32 MiB usa patch BPS. O suporte nativo segue em desenvolvimento.

- O projeto passou a se chamar **Pokémon G World**. O nome anterior permanece nos arquivos das prévias já publicadas.
- Seis áreas de captura e uma casa de descanso abriram na Rota 121. O boletim conecta a Radio Tower ao Centro Espacial.
- O guia inclui as tabelas da expansão. A primeira leva de animações de curva contemplou 27 espécies.

## Integração de Johto e Hoenn na main

**A expansão exige um novo jogo.** Saves e estados de emulador de versões anteriores são incompatíveis. Guarde os arquivos antigos separadamente e escolha **NEW GAME**.

- A expansão registra 493 mapas e 1.397 saídas. A [Rota 114](map-audits/region-interiors.md) liga a casa do pesquisador ao túnel e ao Desert Underpass.
- Elm e Birch indicam onde retomar a pesquisa na outra região. Ao concluir os dois arcos de pesquisa, os professores compartilham pistas de Jirachi e Mew. As pistas não alteram os requisitos dos [encontros](map-audits/legendary-access.md).
- Pikachu, Chansey, Kangaskhan e Doduo ganharam [saltos nas curvas](FOLLOWER_CORNER.md).
- A integração atualiza o código. A validação das duas campanhas em sequência e a publicação de uma nova versão permanecem pendentes.

## v0.5.0-preview.6 — 31/10/2026

- Veneno fora de batalha não desmaia mais, como nas gerações modernas: a cada passo o Pokémon envenenado perde 1 HP até ficar com 1 HP; então o veneno é curado e aparece "{nome} sobreviveu ao veneno! O veneno passou!". Andar envenenado não leva mais ao desmaio nem ao retorno ao Centro Pokémon. Vale para Normal e Hardcore: no Hardcore, o veneno no mapa não causa mais morte permanente.
- Teste novo: passos envenenados pela função real da ROM, no Normal e no Hardcore. Confere que o HP para em 1 com o veneno curado e que o Pokémon saudável não é afetado. Um save antigo com Pokémon a 0 HP envenenado mantém o comportamento original. O texto novo tem tradução PT-BR.

## v0.5.0-preview.5 — 31/10/2026

- Pickup: a chance de achar item depois de vencer uma batalha sobe de 10% para 30%, e os itens passam a depender do nível de quem achou, em cinco faixas (1–20, 21–40, 41–60, 61–80, 81–100). As faixas baixas trazem Potion, Poké Ball e Repel; as altas trazem Max Potion, Full Restore, Max Revive, PP Max, Lucky Egg e Leftovers. Rare Candy vai de 2% a 10% dos achados conforme a faixa. Antes, todo nível usava a mesma tabela, quase só de berries.
- Captura: quando o Pokémon capturado segura um item, a batalha avisa logo depois do "Gotcha!" (por exemplo, "PIKACHU estava segurando LIGHT BALL!").
- Resumo do Pokémon: na página de atributos, o atributo que a natureza aumenta aparece em verde e o que ela reduz em vermelho, como no editor.
- Testes novos: tabelas do Pickup conferidas no código e na ROM (cada sorteio de cada faixa, 1.002 checks); captura pelo script real de batalha, com e sem item, em EN e PT-BR; e a página de atributos do resumo nas 25 naturezas, pelos pixels da tela.
- Editor de natureza: a página mostra os sabores preferido e evitado da natureza escolhida (por exemplo, "Gosta: PICANTE  Evita: SECO" para Adamant), ou "Natureza neutra" quando ela não altera atributos. A dica de controles foi unida à linha de botões.
- Testes das 25 naturezas a partir de uma tabela de referência: efeitos +10%/−10%, nomes, sabores e berries de confusão no código, e atributos, cores do editor e sabores na ROM.
- O teste da interface do cientista percorre as 25 páginas de natureza partindo de um Pokémon Hasty e exige, pelos pixels da tela, exatamente uma linha verde (atributo que sobe) e uma vermelha (que cai), nenhuma nas neutras. A lógica de cores da v0.5.0-preview.4 reprova nele: com natureza atual não neutra, coloria pares a mais.
- Editor de natureza: as cores da prévia agora seguem a natureza escolhida (verde no atributo que ela aumenta, vermelho no que reduz). Antes, a cor comparava com os atributos atuais, então desfazer a natureza atual parecia parte da nova: com um Pokémon Hasty, toda natureza mostrava DEF verde e SPEED vermelho. Os valores calculados já estavam corretos.
- Berries de confusão (Figy, Wiki, Mago, Aguav, Iapapa) passam a usar a natureza escolhida no editor para decidir se o Pokémon não gosta do sabor; antes usavam a natureza original da personalidade.
- Pokémon selvagens, inclusive os lendários de encontro fixo, sempre vêm com item quando a espécie tem item cadastrado: 70% o comum e 30% o raro; com só um dos dois, sempre esse. Antes eram 45% sem item, 50% comum e 5% raro, e os lendários fixos nunca traziam item. Espécies sem item cadastrado continuam sem item.

## v0.5.0-preview.4 — 23/10/2026

- Revisão de interface: rótulo do editor de IVs abreviado para não invadir a tabela; categoria/tipo dos golpes de batalha dentro dos 64 px; cabeçalhos PT-BR revisados; descrições do estojo de TMs reformatadas para o painel de 144 px. Novos testes de largura com fontes nativas e capturas de tela em EN/PT-BR, incluindo golpes novos e Fada. [Escopo e evidências](UI_REVIEW.md).
- Normal libera o editor de EVs desde o início; natureza e IVs continuam exigindo a primeira Liga. Hardcore mantém todos liberados desde o início. Bloqueios conferidos no menu e nas funções de edição.

- Evoluções que exigiam troca com item passam a ocorrer no nível 37, como Kadabra/Machoke/Graveler/Haunter: Steelix, Kingdra, Scizor, Porygon2, Politoed e Huntail. Slowking e Gorebyss, ramos alternativos, usam King's Rock e Deep Sea Scale direto da mochila. Pedras, amizade e beleza não mudam. A Deep Sea Scale ainda não tem fonte na campanha; as oito espécies continuam capturáveis na natureza.
- Times dos treinadores comuns regenerados com as novas evoluções (Kingdra, Politoed, Steelix, Porygon2). Corrigido o balanceador: substitutos de suporte agora evoluem como o resto do time, eliminando Oddish, Nidoran♀, Natu e Jigglypuff acima do nível de evolução.
- Tipo Fada: ícone, nome, tabela de efetividade da geração IX, tipos atuais de 18 espécies (Clefairy, Jigglypuff, Mr. Mime, Togepi, Marill, Snubbull, Ralts, Mawile e famílias) e de Charm/Sweet Kiss/Moonlight (Fada) e Curse (Ghost). Hidden Power nunca resulta em Fada.
- Atributos base da geração IX nas 386 espécies; 41 mudaram. Encontros redistribuídos pelo novo total de atributos (554 de 4.352 slots, 386/386 espécies mantidas) e guias regenerados; treinadores comuns regenerados.
- Nomes de tipo em PT-BR fixados em inglês, como os ícones: o rascunho automático mostrava DARK como "ESTÚDIO" e FLYING como "VOLTAR". O tipo Lutador ainda aparece como "LUTAR", texto compartilhado com o botão de batalha.
- 223 golpes novos no total. A expansão inclui terrenos, salas, Tailwind, Gravity, neve, perigos de campo e efeitos com memória de turno. O lote inicial tinha 167 golpes: 89 com efeitos nativos e 78 com efeitos novos no motor (alterações de atributo com dano, recuo de 50%, presas, crítico garantido, poder variável, atributo trocado no dano, Freeze-Dry, troca após o ataque, Feint, Sucker Punch, Upper Hand, curas de aliado, Meteor Beam, Steel Beam, Final Gambit, Metal Burst, Triple Axel, golpes de tipo/habilidade/status e Infestation). Números, tipo e categoria do PokeAPI; animações reaproveitadas; descrições EN/PT; aprendizado por nível. Hurricane nunca erra na chuva e tem precisão menor no sol. Metronome alcança todos os golpes. Learnsets em 32 bits e relembrador com até 30 golpes.
- Correções de motor encontradas nos testes: golpes sem precisão (Struggle, Tearful Look, Play Nice) não erram mais; Explosion/Self-Destruct não dividem mais a Defesa pela metade (o poder moderno já considera isso); queda de High Jump Kick/Jump Kick e similares passa a ser metade do HP máximo, também contra alvo imune; criação de Pokémon cerca de 2× mais rápida com os learnsets maiores.
- Documentação: categoria por golpe deixa de constar como pendente; checklist aponta a prévia atual.

## v0.5.0-preview.3 — revisão do PT-BR

- Revisadas 354 descrições de golpes, 288 de itens, descrições de habilidades, menus, mensagens principais de batalha e diálogos iniciais.
- Incluídas as falas dos Centros Pokémon e as descrições JSON de itens, ausentes do catálogo anterior.
- Corrigidas as quebras de 2.444 diálogos por largura em pixels e preservada a pontuação junto a nomes/variáveis.
- Protegidos nomes e identificadores; rótulos PODER/PRECIS./CATEG. desenhados em PT-BR no resumo de golpes.
- Encurtada uma fala do tutorial que excedia o espaço reservado para mensagens de batalha; novos testes de chaves, controles e limites de texto.
- Tradução ainda beta: diálogos secundários automáticos e glifos portugueses ausentes da fonte continuam pendentes. [Revisão completa](PTBR_REVIEW.md).

## v0.5.0-preview.2 — revisão da IA

- Corrigidos histórico por combatente, consultas ao parceiro e uso de imunidades pelos scripts de IA.
- Desempate entre golpes por dano/precisão, soma de dano em área, dano fixo e poderes baseados em amizade/HP; Thunder considera clima.
- Clima suprimido também por adversários; coordenação com Protect/Detect aliado e penalidade para dois status no mesmo alvo.
- Surge: Manectric com Static. Agatha/Lance: Gengar com Shadow Ball especial e STAB.
- Novos testes de decisões e batalhas completas isoladas contra ginásios/E4 nos dois modos. [Escopo, resultados e limites](AI_REVIEW.md).

## v0.5.0-preview.1 — 22/10/2026 (migração parcial)

- IA de duplas: desempate de alvo por dano estimado, suporte conforme o plano/limitações do parceiro, duplicação de telas/clima e uso consecutivo de Protect.
- Oito líderes com sets, habilidades, naturezas e EVs explícitos; ajustes de legalidade após a importação dos learnsets.
- Categorias modernas por golpe e dados de poder/precisão/PP/prioridade dos 354 golpes existentes; integração em dano, telas, burn, Hustle e treino por função.
- Todas as 50 TMs existentes à venda em Celadon antes da Liga.
- Categoria reposicionada para não sobrepor EFFECT; descrições ajustadas à largura do painel, com 14 traduções revisadas.
- Learnsets por nível da geração IX (Scarlet/Violet; BDSP ou Legends: Arceus quando a espécie não está em SV) para as 386 espécies, só com golpes existentes na ROM. Golpes de evolução entram no nível da evolução. Compatibilidade das TMs pela geração IX; TMs sem equivalente lá (Hail, Hidden Power, Frustration, Return, Secret Power, Snatch, Double Team, Attract, entre outras) mantêm a compatibilidade anterior; HMs só ganham compatibilidade, nunca perdem. Gerado por `games/super-fire-red/scripts/import_learnsets.py`.
- A geração IX completa e o catálogo expandido de TMs ainda estão pendentes. [Estado e limites](MODERNIZATION.md).

## v0.4.0-dev — 22/10/2026

- Interface do cientista com retrato, painéis, barras, saldo de EVs e comparação de atributos antes de confirmar; edição/cancelamento e restrições por modo preservadas.
- Idioma EN/PT-BR nas opções, salvo na partida; português em beta, majoritariamente traduzido automaticamente, com 84 revisões manuais.
- Corrigido o marcador de palavra da tradução automática (`▁`) que aparecia como símbolo no lugar de espaços em cerca de 6.500 textos PT-BR; corrigidos STATUS, o título da tela de golpes e a descrição do Growl.
- Randomizer opcional após escolher Normal/Hardcore: selvagens, iniciais e treinadores; semente fixa por save, níveis e quantidades preservados.
- IVs 31 e EVs treinados em líderes, rivais, chefes, E4/Campeão e Torre; adaptação do treino às espécies aleatórias.
- Novos testes de dados, menus, captura aleatória e persistência; regressão de lojas nos dois idiomas. [Escopo e limites](FEATURE_TEST_RESULTS.md).
- Campanha completa sem assistência ainda pendente; os 114 checkpoints anteriores pertencem à v0.3.1-dev e usaram assistência.

## Validação assistida de campanha — 21/10/2026 (sem nova ROM)

- 114 checkpoints aprovados: eventos da história, líderes, Liga e revanche completas até créditos, Sevii, Mewtwo, opcionais, quatro circuitos da Torre e três confrontos do rival.
- Mapas/warps auditados e estados finais confirmados em Flash saves de teste; o save final voltou ao campo em outra instância.
- Os testes fornecem equipes, cura e deslocamentos e iniciam scripts diretamente. Não homologam uma campanha normal ou Hardcore sem assistência. [Relatório e limites](CAMPAIGN_TEST_RESULTS.md).

## v0.3.1-dev — 21/10/2026

- Corrigidos os quatro bytes dos IVs compactados, incluindo reconstrução dos lendários errantes.
- Corrigida a leitura do status dos errantes, sem incluir os três campos vizinhos.
- Creches das ilhas e Route 5 respeitam o teto de EXP/nível nos dois modos, com previsão e cobrança coerentes.
- O Marowak fantasma revelado não consome mais a oportunidade de captura da Torre; continua impossível capturá-lo.
- Validados 23 casos de captura, cotas nos 124 mapas de encontros, 28 casos de Pokémon/creche e sete suítes de regressão. Nova compilação limpa do patch reproduziu a ROM.
- [Checklist atualizado](TEST_CHECKLIST.md), [captura](CAPTURE_TEST_RESULTS.md) e [auditoria anterior preservada](TEST_AUDIT_V0_3_0.md). Campanha completa e VBA Link permanecem pendentes.

## Auditoria de testes — 21/10/2026 (sem nova ROM)

- Pesquisa de falhas documentadas por autores de hacks e pelo pret; [checklist de testes](TEST_CHECKLIST.md) com fontes, critérios, reproduções e roteiro manual.
- Sete suítes existentes repetidas e aprovadas, incluindo 46 casos de lojas e 14 variantes da Liga.
- Novos testes nativos: 13 de 18 aprovados. Cinco reprovações identificam três defeitos abertos na v0.3.0-dev: truncamento de IVs compactados, leitura larga do status dos errantes em cenário dirigido e creche acima do teto nos dois modos.
- Adicionados runners e [resumo estruturado](../games/super-fire-red/hack-data/test_audit.json). O `.gba` publicado permanece o mesmo; esta entrada não anuncia correção dos defeitos encontrados.

## v0.3.0-dev — 21/10/2026

- Distribuição das 386 espécies com captura selvagem direta no modo Normal, sem depender de inicial, troca, reprodução ou ticket.
- Encontros e níveis ajustados por etapa; iniciais em slots raros e espécies fortes reservadas às etapas avançadas.
- Todos os 21 lendários/míticos com encontros aleatórios de 1% no pós-Liga, além dos eventos fixos originais. Mew e Deoxys recebem a marca interna necessária para obedecer.
- Celio exige vitória na Liga para iniciar a busca da Ruby, evitando que a Nacional antecipada libere o pós-jogo.
- Corrigido o travamento ao voltar da compra/venda e sair da loja. O Rare Candy adicional usa o estoque original da ROM sem manter referência ao heap recriado pelo mapa.
- Corrigida a apresentação do Rare Candy no balcão de TMs.
- Guias atualizados: [encontros por área](ENCOUNTERS.md), [índice das 386 espécies](SPECIES_LOCATIONS.md) e [resultados das lojas](SHOP_TEST_RESULTS.md).

Validação: 386 espécies distintas geradas a partir de 2.053 slots ativos; bloqueio dos novos lendários antes da Liga; batalha selvagem com Mew; 23 catálogos de lojas nos dois modos, totalizando 46 casos aprovados no mGBA; regras/save do Hardcore; recompilação limpa do patch idêntica à ROM entregue. A campanha completa e o VBA Link não foram validados.

## v0.2.0-dev — 21/10/2026

- Curva elevada: ginásios 18/28/36/44/52/60/68/76; Liga 80/83/86/89 e Campeão 92. Revanche inteira no 100.
- Teto de EXP nos dois modos; treinadores recalibrados e Campeão com treinamento por função.
- Cientista nos 19 Centros com edição gratuita de natureza, EVs e IVs: desde o início no Hardcore, após a Liga no Normal.
- Rare Candy por ₽1 nas lojas comuns e três curas pela enfermeira por Centro, exclusivamente no Hardcore.

O travamento de saída das lojas desta etapa foi corrigido em v0.3.0-dev.

## v0.1.1-dev — 21/10/2026

- Elite Four com adaptações de times campeões oficiais, completadas com espécies das gerações I–III.
- Naturezas e habilidades fixas, IVs 31, EVs por função, itens e golpes definidos para a primeira Liga e as revanches.
- Referências e substituições em [E4_CHAMPIONS.md](E4_CHAMPIONS.md).

## v0.1.0-dev

- Primeiras melhorias de itens, evolução, shiny, Pokédex Nacional e EXP global após o Parcel.
- Equipes e IA revistas para duplas; primeira luta do laboratório preservada em simples.
- Escolha Normal/Hardcore ao criar o save, com persistência das regras.

O histórico resume as etapas. O [README](../README.md) descreve o estado atual e as funcionalidades ainda pendentes.

## Etapa 88 · Acompanhantes

Ajuste de distância e paletas normal e shiny do pacote local. GBA inicializado por 900 quadros. Seis testes nativos passaram em cada plataforma, Windows e Linux. [Detalhes](MULTIREGION_WORKLOG.md) · [Progresso](STATUS.md)

## Etapa 89 · Pistas regionais e curvas

Violet e Slateport receberam 11 pistas bilíngues. Acompanhantes de 32×32 sincronizam a passada com a curva.

## Etapa 90 · Memórias de Johto e Hoenn

Entrevista opcional em Violet com três Dive Balls e uma homenagem assinável ao comboio de Slateport. Novas curvas para acompanhantes terrestres, pesados, planadores e saltadores. Galeria com reprodução lenta.

## Etapa 91 · A gravação e o treino do comboio

O pescador comenta a entrevista de Violet e o engenheiro oferece um exercício de navegação após a assinatura no museu. Acompanhantes em 32×32 ganharam ritmos de curva específicos para trote, passada alta, saltitos e passos rápidos.

## Etapa 92 · Sinais de rádio

A rádio de Goldenrod reproduz o grito gravado após a entrevista de Violet. Antes do resgate, Mossdeep permite escolher entre a mensagem do comboio e instruções para encontrar o navegador. Novas curvas para nadadores, peixes e grandes voadores.

## Etapa 93 · Invasão da rádio e espiões no cais

Em Goldenrod, escolha entre ouvir uma conversa Rocket e pedir o caminho até o estúdio. Em Slateport, uma testemunha pode descrever o próximo espião ou explicar como chegar ao estaleiro. Acompanhantes gelatinosos, pequenos e arredondados ganharam variações nas curvas.

## Etapa 94 · Depois da invasão

A rádio de Goldenrod volta ao ar com notícias do Lago da Fúria. Em Slateport, a carta recuperada traz pistas que mudam após a visita ao pesquisador. Acompanhantes que flutuam, planam ou batem as asas ganharam ritmos de curva próprios.

## Etapa 95 · O farol e a fornalha

A guia do farol orienta a busca e a entrega do remédio de Ampharos. No Monte Chimney é possível testar a válvula na maquete e seguir pistas da equipe Magma após o resgate. Novas passadas nas curvas de quatro grupos de acompanhantes.

## Etapa 96 · O primeiro barco

Após a cura de Ampharos, confira o bilhete da tripulação ou os sinais vindos do cais. Em Lilycove, o pescador orienta a investigação nos esconderijos Aqua e Magma. Cinco grupos de acompanhantes receberam ritmos próprios nas curvas.
