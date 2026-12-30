# Pokémon G World

Explore Kanto, Johto e Hoenn no mesmo save de FireRed. Monte uma equipe entre 386 espécies, enfrente treinadores em duplas e viaje entre regiões para resolver investigações, buscar Alphas e disputar raids.

**Desenvolvimento na `main` · revisão 139 · GBA e PC nativo.** Comece um jogo novo. Saves e estados de emulador de versões anteriores são incompatíveis. A [v0.6.0](https://github.com/matheus013/pokemon-g-world/releases/tag/v0.6.0) é a última versão da série anterior. As mudanças abaixo descrevem o código atual.

[Progresso](#progresso-por-área) · [Mudanças da ROM](#mudanças-da-rom) · [Roadmap](#roadmap) · [Documentação](docs/INDEX.md) · [Histórico](docs/CHANGELOG.md) · [Issues](https://github.com/matheus013/pokemon-g-world/issues)

## Progresso por área

**16 de 28 áreas atingiram a meta definida para o módulo.** A média simples de 87,6% dá o mesmo peso a todas as áreas. A preparação da versão 1.0 está estimada em **65%**. A última partida contínua documentada chegou a Cerulean com uma insígnia e o Helix Fossil.

| Área | Progresso | Status |
|---|---:|:---:|
| Engine e sistemas fundamentais | 95% | 🟢 |
| Geografia de Kanto | 100% | 🟢 |
| Geografia de Johto | 100% | 🟢 |
| Geografia de Hoenn | 100% | 🟢 |
| Conexões entre regiões | 100% | 🟢 |
| Interiores e edificações | 100% | 🟢 |
| Cavernas e puzzles | 100% | 🟢 |
| História de Kanto | 100% | 🟢 |
| História de Johto | 100% | 🟢 |
| História de Hoenn | 100% | 🟢 |
| Integração das campanhas | 100% | 🟢 |
| Eventos de lendários | 100% | 🟢 |
| Distribuição dos 386 Pokémon | 100% | 🟢 |
| Ginásios e Liga | 100% | 🟢 |
| Safari Zones | 95% | 🟢 |
| Raids, hordas e Alphas | 90% | 🟢 |
| Sistemas de qualidade de vida | 95% | 🟢 |
| Randomizer e Hardcore | 90% | 🟢 |
| Tradução PT-BR | 88% | 🟡 |
| Interface | 85% | 🟡 |
| Melhorias gráficas | 100% | 🟢 |
| Sprites direcionais | 100% | 🟢 |
| Animações padrão HeartGold | 100% | 🟢 |
| Balanceamento das três regiões | 15% | 🟣 |
| Inteligência artificial e times | 45% | 🟣 |
| Testes completos de campanha | 0% | 🟣 |
| Documentação | 90% | 🟢 |
| Preparação da release 1.0 | 65% | 🟡 |

🟢 90 a 100% · 🟡 60 a 89% · 🔴 abaixo de 60% · 🟣 adiado para a revisão final.

Os percentuais combinam estimativas históricas e contagens de escopo. Geografia mede conexões no catálogo, história mede etapas implementadas e gráficos medem os casos da bateria visual. Testes completos contam regiões concluídas no mesmo save desde Pallet. Consulte os [critérios e limites de cada indicador](docs/STATUS.md).

## Mudanças da ROM

### Campanha, mapas e exploração

| Módulo | O que mudou | Evidência e limites |
|---|---|---|
| [Geografia](docs/GEOGRAPHY.md) · 100% | Kanto e Sevii recebem conexões com Johto e Hoenn. Há rotas terrestres, marítimas, subaquáticas e acessos por trem e barco. | 604 mapas conectados, 1.616 saídas e 91/91 referências com destino local. Há adaptações dos mapas originais. |
| [Interiores](docs/map-audits/region-interiors.md) · 100% | Centros, lojas, casas, ginásios, estações, Devon Corporation, museus e Centro Espacial. | 345/345 interiores registrados em Johto e Hoenn têm interações. A qualidade de cada serviço ainda pode variar. |
| [Cavernas e puzzles](docs/PUZZLES.md) · 100% | Gelo, plataformas, blocos, ruínas, passagens e desafios com acompanhantes. Inclui Ice Path, Union Cave, Ruínas de Alph, Whirl Islands, Mt. Silver, Seafloor Cavern, Sky Pillar e Victory Road. | 128 áreas subterrâneas e 49 pontos de exploração auditados. |
| [Kanto e conexões](docs/REGIONAL_EVENTS.md) · 100% | Após a Liga, a TV de Pallet indica o embarque em Vermilion. Escolha começar por New Bark ou Littleroot. Há orientações conforme a viagem e retorno a Pallet. | Embarque, relatórios e duas homenagens implementados. |
| [Johto](docs/JOHTO_STORY_AUDIT.md) · 100% | Ovo Misterioso, farol e Ampharos, Lake of Rage, Gyarados vermelho, esconderijo Rocket, Radio Tower, torres de Ecruteak e eventos lendários. | 4/4 avanços principais do roteiro próprio. [Travessias](docs/JOHTO_TRAVERSALS.md). |
| [Hoenn](docs/HOENN_STORY_AUDIT.md) · 100% | Devon, resgate marítimo, transmissor, Mt. Chimney, Jagged Pass, Aqua e Magma, crise dos lendários, Sootopolis e Liga de Ever Grande. | 19/19 avanços principais. [Travessias](docs/HOENN_TRAVERSALS.md). |
| [Integração](docs/REGIONAL_EVENTS.md) · 100% | Quatro investigações, pistas em portos e montanhas, recado no Mt. Silver e epílogo. | Os 100 mapas do último lote têm interações, incluindo serviços e pistas compartilhadas. |

### Batalhas e construção de equipes

- **Ginásios e Liga · 100% dos eventos auditados.** São 24 ginásios. A primeira luta contra o rival no laboratório continua individual. As batalhas regulares de treinadores da base passaram para duplas. A revisão original abrangeu 636 equipes. Líderes e Elite Four da base usam seis integrantes. A revanche da E4 de Kanto chega ao nível 100. [Desafios em ordem](docs/CHALLENGE_TEAMS.md) · [Auditoria regional](docs/ETAPA_103.md).
- **IA e times · 45%.** A IA avalia os dois adversários, precisão, dano no aliado, clima, telas, controle de velocidade, Helping Hand e Protect. Os times da E4 adaptam estratégias de campeões oficiais às espécies disponíveis. A revisão competitiva das três regiões está programada para o fim. [Estratégias da Liga](docs/E4_CHAMPIONS.md) · [Equipes](docs/TRAINER_REVIEW.md).
- **Engine · 95%.** Tipo Fada, atributos atualizados, categorias física, especial e status por golpe, poder, precisão, PP e prioridade revisados. São 577 golpes, dos quais 223 foram acrescentados. O lote de modernização cobre **223/225 (99,1%)**. Ally Switch e Fling continuam pendentes. [Modernização](docs/MODERNIZATION.md).
- **Aprendizado.** As 386 espécies usam referências da geração IX ou, quando ausentes, de jogos anteriores disponíveis. Golpes por evolução entram no nível correspondente. A compatibilidade preserva exceções de TMs antigas e acessos de HMs. Não há Mega Evolução, Z-Moves, Dynamax ou Terastalização.

### Capturas e pós-jogo

- **Distribuição e eventos lendários · 100% do catálogo.** Há fontes de obtenção para as 386 espécies e eventos fixos para os lendários e míticos previstos, incluindo Celebi, Mew, Jirachi, Deoxys, Regis, Latios e Latias, Groudon, Kyogre e Rayquaza. A disponibilidade respeita acessos e marcos da história. [Encontros por área](docs/ENCOUNTERS.md).
- **Safari Zones · 95%.** Kanto cobra ₽500. Johto tem entrada livre e seis áreas com orçamento compartilhado. Há 30 Safari Balls e 600 passos por sessão. A auditoria cobre 16 habitats, 367 posições nas tabelas e 24 saídas em quatro configurações. [Testes de captura e saída](docs/SAFARI_106.md).
- **Raids, hordas e Alphas · 90%.** Encontros terrestres elegíveis usam a tabela abaixo. Surf, pesca, Safari e encontros fixos ficam fora. As frações são por encontro elegível. O bônus de HP vale durante o combate. [Regras](docs/RAIDS_HORDAS_ALPHA.md) · [Testes](docs/ALPHA_106.md).

| Modalidade | Liberação | Chance | Shiny alvo | IVs perfeitos mínimos | HP |
|---|---|---:|---:|---:|---:|
| Alpha | 2 insígnias | 24/512 com duas, depois 16/512 | 1/128 | 2 | 1,25× |
| Horda | 3 insígnias | 8/512 | 1/128 no líder | 3 no líder | 1,25× no líder |
| Raid ★ | 2 a 4 insígnias | 4/512 | 1/64 | 3 | 2× |
| Raid ★★ | 5 a 8 antes da Liga | 4/512 | 1/48 | 4 | 2,5× |
| Raid ★★★ | Após a Liga | 3/512 | 1/32 | 4 | 3× |
| Raid lendária | Após a Liga | 1/512 | 1/32 | 5 | 3× |

Nas hordas, dois guardas precedem o líder capturável. As raids são individuais e o convite mostra espécie e nível. Recusar preserva a tentativa da área. A raid lendária garante um lendário de nível 85 entre 17 espécies distribuídas em oito grupos. A identidade Alpha persiste no PC, na evolução e ao recarregar.

**Contratos repetíveis.** Procure o responsável na Rota 121. Ao receber o prêmio, o destino alterna entre as rotas 121, 29 e 1. Cancelar ou estar com a mochila cheia preserva o destino. O pós-jogo também inclui boletins, uma investigação de frequências em Slateport e a homenagem final. [O último boletim](docs/POSTGAME_1_0.md) · [Contratos](docs/ETAPA_105.md).


### Modos de jogo e treinamento

| Recurso | Normal | Hardcore Nuzlocke |
|---|---|---|
| Teto de experiência | Conforme insígnias e Liga | Mesmo teto. Acima dele o Pokémon fica indisponível temporariamente |
| Treino de raid no PC | EVs desde o início. IVs, natureza e habilidade após a Liga | EVs, IVs, natureza e habilidade desde o início |
| Desmaio | Recuperação normal | Perda permanente após receber as primeiras Poké Balls de Oak |
| Capturas | Sem cota de área | Primeira oportunidade elegível por área, com regras de duplicatas e shiny |
| Batalha | Opções normais | Set fixo. Mochila restrita às bolas permitidas |
| Centros Pokémon | Curas ilimitadas | Três curas por enfermeira em cada um dos 46 Centros com contador próprio |
| Rare Candy | Disponibilidade normal | ₽1 em lojas comuns e revenda por ₽0 |
| Derrota total | Retorno normal | A tentativa termina e o jogador volta ao menu |

**Randomizer e Hardcore · 90%.** Na criação do save, escolha o modo e depois ative ou desative o Randomizer. A semente fica gravada. Mudam iniciais, encontros e equipes de treinadores, com níveis e tamanhos de equipe preservados. Presentes e eventos roteirizados ficam fixos. O jogo não impede o uso de saves anteriores para restaurar uma tentativa. [Configurações](docs/SETTINGS.md) · [Regras completas](docs/HARDCORE.md).

**Qualidade de vida · 95%.**

- Pokédex Nacional desde a entrega da Pokédex inicial. Após entregar o Parcel a Oak, o Exp. Share global pode ser ligado ou desligado. Participantes recebem EXP integral e reservas aptas recebem metade. Ovos e desmaiados ficam de fora.
- TMs reutilizáveis. As 50 TMs da base estão à venda no segundo andar de Celadon antes da Liga. A chance shiny comum é 1/256, preservadas as exceções de geração.
- Evoluções por troca adaptadas ao nível 37, incluindo Alakazam, Machamp, Golem, Gengar, Steelix, Kingdra, Scizor, Porygon2, Politoed e Huntail. King's Rock e Deep Sea Scale permitem escolher Slowking e Gorebyss pela mochila.
- [Criação inteligente e treino pelo PC](docs/CRIACAO_E_TREINO.md). Itens equipados direcionam a herança. Ovos 6×31 naturais exigem uma hora ativa. Os cinco novos consumíveis vêm de raids. O teto de nível da Liga de Kanto avança por batalha de 80 até 92 e chega a 100 depois da vitória. [Guia de jogo](docs/GAME_GUIDE.md).

### Interface, idiomas e gráficos

| Recurso | Implementado | O que ainda precisa de validação |
|---|---|---|
| Interface · 85% | Categoria dos golpes no resumo, batalha e TM Case. Treino com prévia e custo, identificação de Alpha e prévia de raid. Cartão, caixas, teclado, Easy Chat e cassino com rótulos PT-BR. 4.814 campos passaram na medição. | Telas dinâmicas, mensagens longas e navegação nas duas plataformas. |
| PT-BR · 88% | Idioma no início e em Opções. 10.765 substituições revisadas em 12.250 chaves. Pokédex com 386/386 descrições revisadas, 273 categorias, altura em metros e peso em kg. | As 6.191 pendências do catálogo foram tratadas. Falta validar todas as telas em contexto. A fonte preserva o til em Ã, Õ, ã e õ. [Auditoria](docs/ETAPA_107.md). |
| Sprites · 100% | 386 espécies com poses direcionais de 32×32 no pacote local. Cinco NPCs recoloridos, grama, setas e ícones atualizados. Exp. Share e funções dos itens seguem as regras do G World. | [Origem e créditos de Merrp](docs/MERRP.md). O pacote local é necessário para reproduzir o visual. |
| Animações · 100% do conjunto testado | Acompanhante do primeiro lugar, curvas, reações, formas e efeitos de terreno. 416 folhas, 386 curvas e 48 cenários de terreno, forma e clima. | Observar posicionamento em outros percursos. [Bateria visual](docs/ETAPA_104.md). |
| Gráficos · 100% do conjunto testado | PC com saída original, 2× e 4× via F6. Em Opções → Velocidade, selecione de 1× a 10×. As teclas 1–9 e 0 mudam a velocidade. Espaço ou RT acelera temporariamente para 10×. Renderização 3840×2160 em alvo Direct3D 11 na RTX 4070 Ti. | O teste 4K usou uma cena fixa em monitor 1080p. Desempenho sustentado em outras GPUs continua em aberto. |

**Acompanhantes e itens.** A paleta acompanha a variante comum ou shiny. O pacote inclui 27 variantes extras de Unown e três formas climáticas de Castform. A interação com B + A tem reações a poças, areia, grama, gelo e locais específicos. A grama tem cinco quadros e as setas brancas e douradas têm oito. São 375 identificadores de itens compartilhados, com ícone próprio para os oito HMs. O Emblema Magma e o Mapa Antigo podem ser recuperados se a entrega ficar pendente, sem impedir a continuação da história. [Créditos dos recursos](docs/CREDITS.md).

### Versões e testes

**Multiplayer experimental no PC** · Abra `Jogar-LAN.cmd` em dois PCs na mesma rede privada. F8 abre Pokémon Jump, F9 abre Dodrio Berry Picking e F10 abre Berry Crush. [Preparação e limites](docs/LINK_72.md#lan).

[Revisão 139](docs/QA_139.md) · A Safari distingue ENCERRAR de SAIR. F11 alterna a tela cheia no PC. Inclui testes de opções, recuperação de saves e comunicação sem fio.

[Revisão 138](docs/QA_138.md) · Os nomes de itens e golpes ficam em inglês nos dois idiomas. O guia inicial foi corrigido e as oito combinações de novo jogo passaram no GBA, Windows e Linux. [Acompanhe os 20 módulos](docs/UI_72.md).

[Histórico da revisão 137](docs/QA_137.md) · EXP. EQUIPE aguarda confirmação, tradução de nomes revertida na 138 e instruções de viagem revisadas. Acompanhe os [20 grupos da interface](docs/UI_72.md).

[Revisão 136](docs/QA_136.md) · Nomes de 13 medicamentos em português, orientações de Ampharos e do resgate marítimo, vendas e navegação da Bolsa por XInput simulado.

[Revisão 135](docs/QA_135.md) · 95 falas regionais ajustadas. Testes de diálogos no GBA e PC, cancelamento de compras e de gravação do idioma.

[Revisão 134](docs/QA_134.md) · Dez falas revisadas. Cobertura de 50 cenários, compras e erros da loja, nomes com acentos e persistência do idioma ao reabrir o jogo.

[Revisão 133](docs/QA_133.md) · Em PT-BR, segure A sobre uma vogal ou C para escolher o acento ou a cedilha. Novos testes de nomes, opções, compras recusadas e diálogos.

[Revisão 132](docs/QA_132.md) · A fonte agora exibe Ã, Õ, ã e õ. A tela de exclusão avisa que a ação é irreversível e mantém a opção NÃO selecionada. Novos testes cobrem armazenamento, cancelamento da exclusão e revisitas.

[Revisão 131](docs/QA_131.md) · Troca em batalha, cura e consumo de Poções verificados. Foram testadas 28 interações com NPCs e três minijogos entre Windows e Linux. No controle Xbox, B e X permitem voltar.

[Revisão 130](docs/QA_130.md) · Bolsa, equipe e Resumo em batalha testados com comandos automatizados no Windows e Linux. Corrigido o fechamento duplicado da janela de Pokémon Jump.

[Revisão 129](docs/QA_129.md) · Batalha confirmada com controle no Windows. Corrigido o corte no menu da equipe e revisadas 12 mensagens de combate. A auditoria inclui 4.816 medições de interface.

[Revisão 127](docs/QA_127.md) · O PC voltou a exibir os quatro comandos de batalha e a lista de golpes. A equipe revisou mais 14 textos em português e testou treinamento e criação no Windows e no Linux. A validação integral com controle segue aberta.

O Diário de Jornada recebeu sete ajustes de texto em português e correção da expansão das mensagens dinâmicas. A auditoria encontrou 10.765 entradas compiladas e nenhuma chave ausente. A revisão linguística e a navegação integral com controle continuam em aberto.

A ROM GBA e o PC nativo compartilham fontes. As builds nativas de Windows e Linux têm **6/6 casos de inicialização, seleção de modo e save** por sistema. Os testes instrumentados de encontros cobrem 12 cenários por idioma e sistema. Esse conjunto não mede a campanha completa, áudio, multiplayer ou todos os combates. [Compilar para PC](docs/NATIVE_BUILD.md) · [Checklist](docs/TEST_CHECKLIST.md) · [Auditoria 107](docs/ETAPA_107.md).

## Roadmap

| Ordem | Entrega | Progresso de referência | Critério para encerrar |
|---|---|---|---|
| 1 | Interface e português | 85% e 88% | [Interface, controle e missões](docs/UI_UX_110.md) · [#72](https://github.com/matheus013/pokemon-g-world/issues/72) · Revisar variantes de eventos e controle físico. [Minijogos LAN no PC](docs/LINK_72.md#lan). [Teste de cabo](docs/LINK_72.md). |
| 2 | Safari, raids, hordas e Alphas | 95% e 90% | Ampliar os testes de captura do PC para outras áreas Safari e saves de campanha. |
| 3 | Refinamento das três regiões | 100% do roteiro principal | Corrigir pistas, revisitas, diálogos e missões opcionais ainda nas [issues abertas](https://github.com/matheus013/pokemon-g-world/issues). |
| 4 | Sistemas, modos e conveniência | 90–95% por área | Rever limites, serviços, revanches e persistência dos modos. |
| 5 | Balanceamento e IA | 15% e 45% | [Curva de Kanto, Johto e Hoenn e expansão até dez regiões](docs/BALANCEAMENTO_REGIOES.md). Treino implementado, nova curva em planejamento. |
| 6 | Campanhas completas | 0/3 regiões concluídas em sequência | Partir de Pallet, completar as três regiões e o pós-jogo sem teleporte de teste, com um save por modo. [Acompanhamento #25](https://github.com/matheus013/pokemon-g-world/issues/25). |
| 7 | Lançamento 1.0 | 65% de preparação | Resolver bloqueios, validar builds e patches, conferir documentação e publicar notas de versão. |

### Tarefas acompanhadas no GitHub

| Grupo | Escopo |
|---|---|
| Testes de campo | [#68](https://github.com/matheus013/pokemon-g-world/issues/68) · Testado na etapa 107. Safari, uso da mochila em hordas, falha de captura, derrota e paridade no PC |
| Tradução | [#69](https://github.com/matheus013/pokemon-g-world/issues/69) · Catálogo revisado. [#70](https://github.com/matheus013/pokemon-g-world/issues/70) · Revisão visual da etapa 108. [#71](https://github.com/matheus013/pokemon-g-world/issues/71) · Revisão bilíngue das telas secundárias. [#53](https://github.com/matheus013/pokemon-g-world/issues/53) · Seguir as pistas de Olivine e Nova Mauville |
| Kanto | [#40](https://github.com/matheus013/pokemon-g-world/issues/40) · Segunda apresentação da Pokédex Nacional. [#58](https://github.com/matheus013/pokemon-g-world/issues/58) · Explicação das TMs por Brock. [#66](https://github.com/matheus013/pokemon-g-world/issues/66) · Desfecho de Cubone em Lavender |
| Sevii | [#41](https://github.com/matheus013/pokemon-g-world/issues/41) · Amizade no Water Labyrinth. [#42](https://github.com/matheus013/pokemon-g-world/issues/42) · Memorial Pillar e Celadon. [#61](https://github.com/matheus013/pokemon-g-world/issues/61) · Adiar o pedido de Celio |
| Johto e Hoenn | [#46](https://github.com/matheus013/pokemon-g-world/issues/46) · Falas de New Bark. [#52](https://github.com/matheus013/pokemon-g-world/issues/52) · Mapa Antigo e embarque em Slateport. [#64](https://github.com/matheus013/pokemon-g-world/issues/64) · Revisitar o Sr. Pokémon com o Ovo |

**Backlog sem percentual próprio.** HMs de campo sem ocupar golpes, catálogo expandido de TMs, estoque pós-Liga de Celadon, lembrete gratuito de golpes, habilidades ocultas, repetição de encontros fixos derrotados, novas revanches e alternativas de combate nos boletins. O escopo final depende da revisão de cada sistema. [Plano do pós-jogo](docs/POSTGAME_1_0.md).

**Após a 1.0.** Adicionar uma região por vez, validando campanha, viagens de volta e saves antes da próxima. A ordem está aberta. Teto de nível 500 e [combate em tempo real](docs/REALTIME_COMBAT.md) permanecem como propostas sem implementação agendada. [Plano multirregional](docs/MULTIREGION_ROADMAP.md).

**Publicações.** Preservar a v0.6.0 e manter as cinco versões mais recentes do ciclo G World. Use os guias correspondentes à versão instalada.
