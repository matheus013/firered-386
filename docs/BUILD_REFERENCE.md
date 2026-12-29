# Referência técnica do Pokémon G World

[Compilação nativa atual](NATIVE_BUILD.md) · [Validação por versão](TEST_CHECKLIST.md)

## Compilar para GBA ou PC

```sh
make -C games/super-fire-red -f hack.mk gba   # ROM GBA
make -C games/super-fire-red -f hack.mk pc    # executável nativo: Windows no WSL, Linux fora do WSL
```

No Windows, execute pela raiz com `wsl -d Ubuntu -u root -- make -C games/super-fire-red -f hack.mk pc`. Instale as dependências adicionais uma vez com `make -C games/super-fire-red -f hack.mk setup-native`. Saídas: `games/super-fire-red/output/pokemon-g-world-dev.gba` e `games/super-fire-red/output/pc/windows/pokemon-g-world.exe` (ou `games/super-fire-red/output/pc/linux/pokemon-g-world`). O port PC compila a engine em C para x86, usa SDL2 e está em fase experimental; a campanha completa e a conectividade ainda não foram validadas nele. [Instalação, comandos, controles e testes](NATIVE_BUILD.md).

## Compilação do código-fonte

Base: [pret/pokefirered](https://github.com/pret/pokefirered), revisão `ce6406d8c2eaf46d543c8a2606de0c3cb1951982`. Compilador: [pret/agbcc](https://github.com/pret/agbcc), revisão `da598c1d918402c42c0c0d7128ba14567f3175e9`. O repositório inclui os fontes completos em `games/super-fire-red/`, o compilador em `games/super-fire-red/tools/agbcc/`, sem submódulos. A base original fixada também acompanha o projeto em `games/super-fire-red/hack-data/upstream/pokefirered-base.tar.gz`, com SHA-256 no manifesto; os geradores e a compilação de referência funcionam sem um repositório Git interno. O patch cumulativo é preservado como formato alternativo de distribuição.

No Linux ou Ubuntu/WSL:

```bash
sudo apt update
sudo apt install build-essential binutils-arm-none-eabi libpng-dev pkg-config git ca-certificates python3
git clone https://github.com/matheus013/pokemon-g-world.git
cd pokemon-g-world
bash games/super-fire-red/scripts/setup.sh
bash games/super-fire-red/scripts/build.sh hack
```

Resultado: `games/super-fire-red/output/pokemon-g-world-dev.gba`. `bash games/super-fire-red/scripts/build.sh baseline` compila a base original e verifica seu checksum. O build usa cache no sistema de arquivos Linux e deixa logs em `games/super-fire-red/output/`. No Windows, execute pelo Ubuntu/WSL; wrappers PowerShell existentes usam a distribuição `Ubuntu`.

`games/super-fire-red/patches/current.patch` é um patch de **fontes**, não de ROM. `0001-initial-improvements.patch` é histórico da primeira etapa: não aplique os dois. Para exportar mudanças locais de `games/super-fire-red/`, use `python3 games/super-fire-red/scripts/export_source_patch.py`. O setup preserva checkouts existentes com mudanças diferentes das esperadas.

## Verificação e limitações

A versão atual tem [testes de funcionalidades e regressão](FEATURE_TEST_RESULTS.md). O relatório de campanha abaixo é histórico, da v0.3.1-dev, e usa assistência.

[Relatório de campanha e pós-jogo](CAMPAIGN_TEST_RESULTS.md): execução assistida no Normal, com limites e evidências no save. Não certifica uma partida normal ou Hardcore sem assistência.

Verificações realizadas em 20 e 21/10/2026:

- Base original com `make compare`: checksum confirmado. Hack compilada e inicializada no mGBA.
- Auditoria das equipes: quantidade, especialidade, legalidade dos golpes, repetições e dano ao aliado.
- Testes nativos da pontuação de suporte e condições de alvo/parceiro.
- Entrada em batalha: laboratório simples, dupla normal e um contra dois, alcançando seleção de ação.
- Hardcore: captura, duplicatas, shinies, presentes, perdas, cura/PC, limites, Normal, estrutura do save e gravação/recarga em nova instância.
- Seleção dos modos, cancelamento, confirmação, tela de fim e derrota real de um contra dois.
- Patch de fontes conferido contra a base original e alterações sem erros de whitespace.
- v0.1.1-dev: oito lutas da E4 executadas no mGBA, com auditoria dos seis adversários criados (espécies, níveis, golpes, itens, naturezas, habilidades, EVs e IVs) e avanço de três a cinco turnos por teste. As três fixtures de batalha comuns e as regras/save do Hardcore passaram novamente.

A versão v0.2.0-dev também verifica os ajustes de atributos, bloqueios por modo, estoque/preço do Rare Candy, contadores independentes de três curas e recarga em nova instância. A interação real com o cientista valida edição, cancelamento, confirmação, saída e reabertura; a enfermeira cura três vezes e recusa a quarta sem recuperar HP. As 14 variantes de E4/Campeão tiveram seus seis integrantes auditados em memória e avançaram quatro a seis turnos. A recompilação do patch sobre fontes limpas gerou ROM idêntica.

v0.3.0-dev: auditoria de cobertura e limites da distribuição, criação real dos 2.053 slots ativos na ROM de teste (386 espécies distintas), trava dos 21 lendários antes da Liga e entrada em batalha selvagem com Mew no mGBA.

Os [testes assistidos de campanha e pós-jogo](CAMPAIGN_TEST_RESULTS.md) aprovaram 114 checkpoints, incluindo lutas concluídas, dois Halls da Fama, Celio, Mewtwo, opcionais e os quatro cursos da Torre com oito andares/prêmio. Foram usados warps, scripts iniciados diretamente e equipes fornecidas; **campanha normal sem assistência, tentativa Hardcore completa e trocas no VBA Link continuam sem homologação**. Podem existir problemas de balanceamento/compatibilidade. O resultado continua sendo uma ROM de GBA para emuladores.

Para repetir os testes após compilar, instale também `libmgba-dev` e `mgba-sdl` no Ubuntu/WSL:

O [checklist de testes](TEST_CHECKLIST.md) reúne fontes da pesquisa, escopo de cada aprovação, resultados estruturados e roteiro manual. `python3 games/super-fire-red/scripts/run_regression.py` repete as sete suítes abaixo. `python3 games/super-fire-red/scripts/test_community_cases.py` executa 28 casos de Pokémon/creche; `python3 games/super-fire-red/scripts/test_capture_rules.py` executa 23 casos de captura. Todos passaram na v0.3.1-dev. A auditoria de integridade está em `games/super-fire-red/scripts/audit_release.py` e exige os assets locais da versão selecionada (padrão v0.4.0-dev).

```bash
python3 games/super-fire-red/scripts/balance_trainers.py --check
python3 games/super-fire-red/scripts/balance_encounters.py --check
python3 games/super-fire-red/scripts/generate_guides.py --check
python3 games/super-fire-red/scripts/test_encounters.py
python3 games/super-fire-red/scripts/test_shops.py
python3 games/super-fire-red/scripts/test_trainer_battles.py
python3 games/super-fire-red/scripts/test_elite_four.py
python3 games/super-fire-red/scripts/test_hardcore.py
python3 games/super-fire-red/scripts/test_training.py
python3 games/super-fire-red/scripts/test_training_ui.py
python3 games/super-fire-red/scripts/test_natures.py
python3 games/super-fire-red/scripts/test_pickup.py
python3 games/super-fire-red/scripts/test_capture_item.py
python3 games/super-fire-red/scripts/test_summary_natures.py
```

`test_natures.py` confere as 25 naturezas com a tabela de referência em `games/super-fire-red/hack-data/nature_reference.json` (atributo +10%/−10%, nomes, sabores e berries de confusão). `test_ai_move_native.py` usa a mesma tabela para conferir, na ROM, os atributos calculados, as cores do editor, os sabores e a natureza em batalha.

`test_pickup.py` confere as tabelas do Pickup: 30% por batalha, cinco faixas de nível com pesos que somam 100 e só itens reais. `test_ai_move_native.py` sorteia cada valor de cada faixa na ROM. `test_capture_item.py` roda o script real de captura e confere a mensagem do item segurado em EN e PT-BR. `test_summary_natures.py` abre o resumo nas 25 naturezas e confere as cores dos atributos na tela.

## Créditos

Base: [pret/pokefirered](https://github.com/pret/pokefirered). Compilador: [pret/agbcc](https://github.com/pret/agbcc). Testes de execução: [mGBA](https://mgba.io/). Pokémon pertence aos seus respectivos titulares. Projeto de fãs, sem afiliação oficial.

Mapas regionais em desenvolvimento: Hoenn a partir de [pret/pokeemerald](https://github.com/pret/pokeemerald); Johto a partir de [HNS_modern](https://github.com/resetes12/HNS_modern), com tilesets de Kertra (Crystal Advance), Ekat99, TheDeadHeroAlistair e Johto Redrawn Team. [Créditos completos e situação de licença](CREDITS.md).

## Testes de equipes e dificuldade

[Testes dos 35 desafios e classificação por modo](CHALLENGE_BALANCE_TESTS.md) e [equipes testadas, golpes e origens](CHALLENGE_TEAMS_TESTED.md).

Combates executados no motor nativo, com preparação reconstruída a partir dos fontes. Incluem blocos consecutivos da Liga; não certificam caminhada, capturas ou campanha natural completa. Randomizer OFF. A ROM não foi alterada.

## Estrutura do repositório

- `README.md` e `docs/`: documentação do jogo.
- `games/`: código do G World.
- `games/super-fire-red/`: esta hackrom. A raiz é o decomp [pret/pokefirered](https://github.com/pret/pokefirered) modificado (fontes, mapas, gráficos, áudio e o `Makefile` do decomp), e ao lado ficam as ferramentas da hack:
  - `games/super-fire-red/hack.mk`: comandos de build (`make -C games/super-fire-red -f hack.mk gba`, `pc`, `baseline`, `setup`, `guides`);
  - `games/super-fire-red/scripts/`: automação, geradores e testes;
  - `games/super-fire-red/hack-data/`: dados, validações, localização e fontes fixadas;
  - `games/super-fire-red/native/`: port nativo para PC;
  - `games/super-fire-red/patches/`: patch cumulativo alternativo;
  - `games/super-fire-red/tools/agbcc/`: fontes do compilador fixado, com seus avisos e licenças originais.

`games/super-fire-red/output/`, `.build/`, caches de Python, saves e builds temporários não são versionados. A ROM pronta permanece disponível nos Releases. Os fontes incluídos são listados em `games/super-fire-red/hack-data/vendor_sources.json`; as origens e revisões foram preservadas.

[Validação de clone completo](../games/super-fire-red/hack-data/full_source_validation.json): preparo, geradores, exportação do patch, compilação do compilador do zero e ROM idêntica à prévia validada.
