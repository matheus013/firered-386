# 1. Progresso por área

Etapa 110. [Interface, missões e velocidade](UI_UX_110.md). [Cabo e limites do link](LINK_72.md). [Interface bilíngue, filtros e persistência](UI_UX_109.md). [Interfaces e limites](UI_UX_108.md). [Catálogo e testes nativos](ETAPA_107.md). [Revisão visual](UI_UX_107.md). As estimativas de interface e idioma incluem a conferência em jogo ainda pendente. [Auditoria e limites](ETAPA_106.md). [Interface, PT-BR, Safari e encontros](ETAPA_105.md). [Auditoria dos 604 mapas](GEOGRAPHY.md) e das histórias de [Johto](JOHTO_STORY_AUDIT.md) e [Hoenn](HOENN_STORY_AUDIT.md). Geografia mede cobertura do catálogo da etapa 98 e conexão dos mapas registrados. Os percentuais não certificam equivalência visual ou travessia integral. As estimativas históricas permanecem para módulos sem medição integral. A auditoria 106 detalha os testes pontuais e as lacunas. As linhas de sprites e campanha usam as medidas descritas abaixo. Conserve esta ordem e estas três colunas nos relatórios de status geral.

| Área | Progresso | Status |
|---|---:|:---:|
| Engine e sistemas fundamentais | 95% | 🟢 |
| Geografia de Kanto | 100% | 🟢 |
| Geografia de Johto | 100%¹ | 🟢 |
| Geografia de Hoenn | 100%¹ | 🟢 |
| Conexões entre regiões | 100%⁶ | 🟢 |
| Interiores e edificações | 100%³ | 🟢 |
| Cavernas e puzzles | 100%⁴ | 🟢 |
| História de Kanto | 100%⁶ | 🟢 |
| História de Johto | 100%² | 🟢 |
| História de Hoenn | 100%² | 🟢 |
| Integração das campanhas | 100%⁵ | 🟢 |
| Eventos de lendários | 100%⁶ | 🟢 |
| Distribuição dos 386 Pokémon | 100% | 🟢 |
| Ginásios e Liga | 100%⁷ | 🟢 |
| Safari Zones | 95% | 🟢 |
| Raids, hordas e Alphas | 90% | 🟢 |
| Sistemas de qualidade de vida | 95% | 🟢 |
| Randomizer e Hardcore | 90% | 🟢 |
| Tradução PT-BR | 88% | 🟡 |
| Interface | 85% | 🟡 |
| Melhorias gráficas | 100%⁸ | 🟢 |
| Sprites direcionais | 100% | 🟢 |
| Animações padrão HeartGold | 100%⁸ | 🟢 |
| Balanceamento das três regiões | 15% | 🟣 |
| Inteligência artificial e times | 45% | 🟣 |
| Testes completos de campanha | 0% | 🟣 |
| Documentação | 90% | 🟢 |
| Preparação da release 1.0 | 65% | 🟡 |

🟢 90–100% · 🟡 60–89% · 🔴 abaixo de 60% · 🟣 adiado por decisão de projeto.

⁵ [Integração narrativa prevista](REGIONAL_EVENTS.md). Implementados o embarque, as orientações regionais, a entrega dos dois relatórios e o retorno a Pallet nas duas homenagens. Os cenários preparados não medem a conclusão no mesmo save.

³ [Cobertura dos interiores registrados](map-audits/region-interiors.md) de Johto e Hoenn. 345/345 têm interações locais. A contagem não avalia cada serviço, decoração ou percurso de Kanto.

⁴ [Catálogo da expansão](PUZZLES.md) em Johto e Hoenn. A auditoria estrutural cobre 128/128 áreas subterrâneas e 49/49 pontos de exploração, com testes pontuais no mGBA. O percentual mede a cobertura desse escopo. A estimativa histórica de 85% não era uma contagem. Não há certificação da campanha completa ou de todos os estados opcionais.

² Cobertura de implementação dos estados numerados do roteiro do G World. Johto tem 4/4 avanços e Hoenn 19/19. Esta métrica substitui as estimativas históricas de 70% e 75%. Os [100 mapas da expansão recente](REGIONAL_EVENTS.md) têm scripts de interação, incluindo serviços e pistas. A validação integral no mesmo save continua pendente. Não há percentual validado para a totalidade dos eventos opcionais nas 604 áreas.

¹ Há um destino local para cada referência do catálogo, incluindo adaptações. Os testes pontuais dependem de estados preparados.

- Sprites direcionais mede cobertura com o pacote local Merrp, 386/386 espécies. A revisão visual continua.
- Testes completos mede regiões concluídas desde Pallet no mesmo save sem teleportes, 0/3. O painel anterior estimava 40% para testes em andamento. As campanhas completas ficam para a fase de balanceamento. Por enquanto, executar apenas testes pontuais. O percurso documentado chegou a Cerulean com uma insígnia.
- Preparação da release acompanha o trabalho de publicação. Os módulos têm pesos diferentes e não há média geral validada.

⁶ [Cobertura do catálogo da etapa 102](KANTO.md). O percentual mede presença dos marcos listados, quatro grupos de conexões testados e 21 espécies com eventos fixos. A campanha contínua segue no backlog.


⁷ [Etapa 103](ETAPA_103.md). Cobertura dos eventos dos 24 ginásios e dos registros das Ligas. Oito líderes de Kanto e a revanche de Indigo foram verificados nos scripts. O balanceamento e a partida contínua mantêm seus próprios indicadores.

⁸ [Etapa 104](ETAPA_104.md). Percentuais de cobertura da bateria gráfica definida para o pacote local. Animações incluem 416/416 folhas nos testes de movimento, 386/386 curvas no mGBA e 48/48 cenários de terreno, forma e clima. Vídeo inclui as 16 combinações de saída SDL e três modos em alvo 4K na RTX 4070 Ti. A cobertura não certifica equivalência visual integral a HeartGold, todos os mapas, todas as GPUs ou FPS de campanha.
