# Histórico regional até a etapa 83

Estes registros descrevem diferentes versões. Consulte o [estado atual](../README.md) e o [diário](MULTIREGION_WORKLOG.md) para conferir avanços posteriores.

## Caminho até a versão 1.0

A meta da [versão 1.0](MULTIREGION_ROADMAP.md) é reunir Kanto, Johto e Hoenn com as três campanhas completas. Depois da 1.0, cada expansão regional acrescentará uma região por vez. A próxima região ainda está em aberto.

[Plano de pós-jogo da 1.0](POSTGAME_1_0.md) — Investigações de Slateport, Olivine e Vermilion implementadas, com homenagem em Goldenrod. Contratos repetíveis na Rota 121 e alternativa de combate em Slateport disponíveis na branch.

[Compilação nativa para PC](NATIVE_BUILD.md) — Use `make -C games/super-fire-red -f hack.mk pc` para gerar a ROM e o executável da mesma versão. Use `check-pc` para conferir os dois arquivos.

## Johto e Hoenn em desenvolvimento

[Índice da documentação](INDEX.md) · [Histórico](CHANGELOG.md) · [Testes pendentes](TEST_CHECKLIST.md)

A branch de expansão, após a prévia v0.6.0-preview.1, tem **504 mapas registrados**, incluindo
222 em Johto e 282 em Hoenn. A contagem inclui interiores e as 57 rotas
numeradas das duas regiões. As campanhas regionais continuam em desenvolvimento.
[Veja os encontros, a descida e os testes de save](map-audits/region-interiors.md#lendários-e-esconderijos).
[Veja a cobertura de captura das 386 espécies e as exceções dos lendários](map-audits/legendary-access.md).
Mew em Faraway Island, Jirachi em Mossdeep e Deoxys em Birth Island completam os eventos fixos das 21 espécies lendárias e míticas.
[Missão do farol, diário do navio e Trick House](map-audits/region-interiors.md#farol-diário-de-bordo-e-trick-house) estão em desenvolvimento após a prévia.
A branch inclui [Alphas, hordas e raids](RAIDS_HORDAS_ALPHA.md), a lenda de Azalea, o posto da Rota 121 e [novos eventos em Ecruteak e Fiery Path](map-audits/region-interiors.md#ecruteak-e-fiery-path). Após a Liga, raids lendárias garantem um dos 17 lendários no nível 85.
A [Safari Zone de Hoenn e a transmissão entre as regiões](map-audits/region-interiors.md#safari-zone-de-hoenn-e-boletim-costeiro) agora incluem comedouros, bicicleta nos trilhos, Rock Smash e uma missão de resgate entre Goldenrod, Olivine e Mossdeep.
O [resgate de Olivine a Mossdeep](map-audits/region-interiors.md#resgate-pela-rota-124) passou em 412 passos contínuos com repelente. A [missão do transmissor](map-audits/region-interiors.md#transmissor-reserva) passou em 2.195 passos contínuos pelos esconderijos Rocket, Magma e Aqua. O [Ovo Misterioso](map-audits/region-interiors.md#ovo-misterioso) foi acompanhado da casa do Sr. Pokémon à eclosão. A [vitória de Hoenn](map-audits/region-interiors.md#registro-e-transmissão-da-vitória) foi registrada no Hall da Fama e anunciada em Goldenrod em 1.449 comandos contínuos no mGBA, com as vitórias anteriores preparadas.

[Testes de campanha](CAMPAIGN_TEST_RESULTS.md) cobrem um jogo novo até Mt. Moon com a primeira insígnia e save na Rota 4 e duas partidas separadas de Vermilion até o Sr. Pokémon e a Devon. Ainda falta ligar os percursos no mesmo save.

Os testes usam cópias locais e a versão publicada permanece em separado.

| Área | O que já funciona | Evidência e limites |
|---|---|---|
| [Memória e mapas](MULTIREGION_ROADMAP.md#capacidade-para-os-próximos-interiores) | 12.492 bytes de EWRAM estática livres. Os novos interiores de Johto usam o grupo 46. | A Ajuda requer um bloco temporário de 16 KiB no heap. Quatro casos de restauração no mGBA. |
| [Serviços e interiores](map-audits/region-interiors.md) | Sete ginásios com puzzles e corredor livre em Olivine, Devon e lojas de departamentos | Compras, retornos e saves em locais específicos no mGBA. Elm e Birch indicam a outra região e compartilham pistas de Jirachi e Mew. Ainda faltam eventos de história. |
| [Acompanhantes](FOLLOWER_CORNER.md) | 386 espécies com movimentos atribuídos, 120 com sprites direcionais de campo e 266 com ícones, incluindo as 28 formas de Unown | Animações com os dois quadros de cada ícone. Oclusão parcial perto de telhados. |
| [Geografia](MULTIREGION_ROADMAP.md) | 1.416 saídas registradas, balsa Slateport–Lilycove e ciclovia da Rota 110 | A ciclovia passou nos dois sentidos a pé e de bicicleta, sem batalhas. |

| Marco | Estado | Critério de conclusão |
|---|---|---|
| Fontes de mapas | Pesquisadas; arquivos reais conferidos | Selecionar origem, registrar créditos e dependências |
| Inventário técnico | 518/957 mapas auditados; 13/100 IDs coincidentes | Classificar regiões e resolver dependências antes da importação |
| Importação piloto | Pilotos e percurso contínuo inicial validados | Ampliar os testes à geografia e campanha completas |
| Johto | 222 mapas, Trainer Hill pela Rota 40, programa de rádio com o ancião de Dragon’s Den, evento de Celebi e cinco encontros lendários fixos, Gyarados vermelho, creche da Rota 34, casas nas Rotas 26 a 28 e no Lake of Rage, fazenda e celeiro da Rota 39, capturas na Safari Zone, Centros no portão da Safari e no Mt. Silver, esconderijo de Mahogany, Radio Tower até o 5º andar, Slowpoke Well, Mt. Mortar, Whirl Islands, Ruínas de Alph ligadas a Union Cave, Burned Tower, Bell Tower, oito ginásios com percurso até o pedestal e volta, trem Goldenrod–Saffron, subterrâneo de Goldenrod e interiores de cidades | Completar interiores, andares restantes, eventos e percurso |
| Hoenn | 282 mapas, Scorched Slab, Altering Cave, Rayquaza, Latios, Latias, as três ruínas dos Regis, Jagged Pass, 11 mapas dos esconderijos Aqua e Magma, Groudon e Kyogre, teleférico da Rota 112, Mt. Chimney, creche da Rota 117, Granite Cave, oito ginásios, Liga, portos e áreas subaquáticas | Completar áreas restantes, interiores, eventos e travessias aquáticas |
| Integração multirregional | Balsa, mapas regionais, Fly, cura e save/Continue implementados | Ampliar cobertura das cidades, quest log e saves antigos |
| Eventos e progressão | May e Silver em duplas, interferência em Mahogany, invasão da Radio Tower, boia falsa e confrontos Aqua e Magma em Slateport e resgate após Rayquaza | Desafios completos e percurso de campanha sem bloqueios |

Validação de 17/11: **1.552 casos instrumentados aprovados**, mais 39 testes Python e 2 testes nativos de portas. Há também um percurso contínuo dos
pilotos entre Vermilion, Hoenn e Johto com 245 operações de entrada. Os demais casos
posicionam o jogador no cenário. Nove casos cobrem Surf/desembarque e oito
conexões marítimas; as interações locais dos nadadores estão cobertas. A batalha
da Beth de Johto ainda tem uma lacuna de cobertura. Isso **não equivale a concluir as campanhas**.

A [travessia de Dewford a Slateport](DEWFORD_SLATEPORT.md) passou no mGBA
em 254 passos contínuos, incluindo entrada e saída do Centro de Slateport, com Repel e treinadores já vencidos. A validação dessa etapa incluiu 42 testes Python. Veja o [guia de qualidade visual](QUALIDADE_VISUAL.md).

[Pesquisa de fontes e roadmap de mapas](MULTIREGION_ROADMAP.md).
[Diário de implementação e testes](MULTIREGION_WORKLOG.md) ·
[Sequência e times dos desafios dos pilotos](REGION_PILOT_CHALLENGES.md).
Super Z-A e o projeto Super HeartGold/SoulSilver foram retirados desta cópia do
repositório e arquivados externamente. Seus workflows também foram retirados.

O README fica na raiz; os guias, relatórios de testes e o histórico de mudanças ficam em `docs/`. Os comandos de reprodução continuam sendo executados na raiz do projeto.

**[Baixar v0.6.0](https://github.com/matheus013/pokemon-g-world/releases/tag/v0.6.0)** · Última versão da série 0.6. Para aplicar o patch BPS, use FireRed USA 1.0. [Histórico e política de versões](CHANGELOG.md).


**Desenvolvimento após v0.4.0:** há revisão da IA/ginásios, categorias por golpe, correção de sobreposição e importação parcial dos learnsets recentes. Estas mudanças ainda não completam a geração IX nem atualizam automaticamente a Release antiga. [Estado exato, testes e pendências](MODERNIZATION.md). [Revisão da IA dos líderes/E4](AI_REVIEW.md).

Hack de Pokémon FireRed para GBA, com foco em duplas e melhorias de qualidade de vida. O escopo agora inclui expandir o mundo com Johto e Hoenn; a build existente ainda usa os mapas de Kanto/Sevii. **Versão de desenvolvimento, ainda incompleta.** As 386 espécies já estão distribuídas em encontros capturáveis; as demais melhorias pendentes estão listadas abaixo.

Guias: [onde capturar cada uma das 386 espécies](SPECIES_LOCATIONS.md) · [times dos desafios em sequência](#times-dos-desafios-em-sequência) · [encontros por rota, níveis e probabilidades](ENCOUNTERS.md) · [catálogo de todos os treinadores](TRAINER_REVIEW.md).

[Avaliação de balanceamento da v0.4.0-dev](BALANCE_REVIEW.md): comparação entre Normal/Hardcore, gargalo de EXP na Liga, preparação dos desafios e restrições de cura. É uma auditoria de dados e modelos; a campanha completa sem assistência continua pendente.

**Validação anterior, v0.3.1-dev:** corrigidos os três bugs da auditoria (IVs, status dos errantes e teto da creche) e o consumo indevido de cota pelo Marowak fantasma. Passaram 23 casos de captura, com cotas nos 124 mapas de encontros, 28 casos de Pokémon/creche e sete suítes de regressão. Veja o [checklist e pendências manuais](TEST_CHECKLIST.md) e os [testes de captura](CAPTURE_TEST_RESULTS.md).
