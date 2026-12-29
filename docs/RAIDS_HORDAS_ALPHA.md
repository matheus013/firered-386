# Raids, hordas e Pokémon Alpha

## Implementação na branch de expansão

As mudanças são posteriores à prévia v0.6.0-preview.1. Em encontros terrestres aleatórios elegíveis, o jogo sorteia uma modalidade depois de aplicar o Repel e o Randomizer. Pesca, Surf, Safari, fantasmas, encontros fixos, errantes e espécies originalmente sorteadas como lendárias ou míticas ficam fora. Os números abaixo são por encontro elegível, não por passo.

| Modalidade | Liberação | Frequência | Shiny alvo | IVs 31 mínimos | HP na luta |
|---|---|---:|---:|---:|---:|
| Alpha | 2 insígnias | 24/512 com duas, depois 16/512 | 1/128 | 1 | 1,25× |
| Horda | 3 insígnias | 8/512 | 1/128 no líder | 1 no líder | 1,25× no líder |
| Raid 1 | 2 a 4 insígnias | 4/512 | 1/64 | 1 | 2× |
| Raid 2 | 5 a 8 insígnias antes da Liga | 4/512 | 1/48 | 2 | 2,5× |
| Raid 3 | Após a Liga | 3/512 | 1/32 | 3 | 3× |
| Raid lendária | Após a Liga | 1/512 | 1/32 | 3 | 3× |

- **Horda.** Enfrente dois guardas comuns e o líder Alpha da mesma espécie em sequência. Só o líder aceita bolas. A regra de captura do Hardcore considera o líder e a área uma vez.
- **Raids.** O convite aparece antes da batalha. Recusar preserva a tentativa da área. A luta é individual e a captura usa as regras normais durante o combate. Derrotar o chefe encerra a oportunidade. A raid comum usa a espécie local sorteada e aumenta o nível em até 3, 5 ou 8, respeitando o teto ao aplicar o bônus.
- **Raid lendária.** O chefe tem nível 85. A lista exclusiva contém Articuno, Zapdos, Moltres, Mewtwo, Raikou, Entei, Suicune, Lugia, Ho-Oh, Regirock, Regice, Registeel, Latias, Latios, Kyogre, Groudon e Rayquaza. A seleção ocorre depois do Randomizer. Os quatro míticos seguem disponíveis pelos seus outros encontros.
- **Captura.** O HP extra é temporário e preserva a proporção restante na captura. Pokémon com 1 HP máximo não recebem aumento. A marca ALPHA aparece ao lado do número da Pokédex e pode coexistir com a estrela shiny. As chances de brilho incluem o sorteio comum de 1/256 e são alvos aproximados.

### Evidências no mGBA

Testes em `games/super-fire-red/scripts` usam cópias descartáveis compiladas e cenários instrumentados.

| Teste | Resultado |
|---|---|
| `test_alpha_generation.py` | 11 casos de progressão e 512 sorteios lendários por modo do Randomizer. Todas as 17 espécies apareceram em cada modo. Verificadas duplicatas e tentativa de captura no Hardcore. |
| `test_alpha_traits.py` | 12 cenários de atributos, brilho e entrega à equipe. |
| `test_alpha_battle.py` | 6 cenários preparados com captura por Master Ball. Os guardas foram vencidos em sequência e o HP dos chefes voltou ao normal. |
| `test_raid_invite.py` | 8 cenários em português e inglês, com aceitação e recusa no Hardcore. |
| `test_summary_alpha.py` | 10 telas comparadas, incluindo Alpha shiny. |

Os sorteios forçados validam regras de geração. Ainda falta medir frequências em uma campanha longa.

### Persistência no PC e na evolução

O teste `test_alpha_save.py` usa três Pikachu preparados no mGBA. Com a equipe cheia, a rotina de entrega envia os três ao PC. O teste grava o save, reinicia o emulador e retira os Pokémon pelas rotinas de armazenamento. A cena de evolução transforma o Alpha shiny em Raichu com o alvo calculado para Thunder Stone. Após salvar e reiniciar novamente, o teste confirma as espécies na equipe e as vagas livres no PC.

A marca, o brilho, os seis IVs, a personalidade e o treinador original foram idênticos nas três leituras. O Alpha shiny manteve três IVs perfeitos, o Alpha comum manteve um e o controle continuou sem marca. O teste usa a memória flash emulada e chama as rotinas diretamente. A navegação manual nos menus, trocas e reprodução ficam fora dessa verificação.

## Estudo original de design

O restante registra propostas anteriores. Os números e comportamentos implementados estão na tabela acima. Pontos fixos renováveis, dois aliados contra um chefe, captura após vitória e multiplayer permanecem fora desta entrega.

## Encontros e progressão

| Encontro | Liberação | Chance shiny por alvo elegível | IVs 31 garantidos | HP temporário |
|---|---|---:|---:|---:|
| Selvagem comum | Atual | 1/256 | 0 | 1× |
| Alpha solitário | 2 insígnias | 1/128 | 1 | 1,25× |
| Líder Alpha da horda | 3 insígnias | 1/128 | 1 | 1,25× |
| Raid ★ | 2–4 insígnias | 1/64 | 1 | 2× |
| Raid ★★ | 5–8 insígnias, antes da Liga | 1/48 | 2 | 2,5× |
| Raid ★★★ | Liga vencida | 1/32 | 3 | 3× |

As raids oferecem cerca de 4×, 5,33× e 8× a chance comum. São probabilidades finais. Não somar bônus de horda, Alpha e raid. Sortear atributos distintos para os IVs 31 depois da geração normal, manter os demais e recalcular os atributos. O chefe capturado conserva os mesmos IVs, personalidade, natureza, sexo, habilidade, brilho e marca. O HP extra termina ao capturar. O editor de IVs existente continua valendo.

- **Alpha selvagem.** Converter 1 em 64 encontros aleatórios elegíveis. Escolher uma espécie local com o nível normal da área mais 2, limitado pelo teto. Manter Repel, taxas das tabelas, bloqueios shiny e eventos especiais. Excluir lendários, míticos, errantes, encontros roteirizados, Safari, tutoriais e instalações de batalha.
- **Horda.** Reservar 1 em 128 encontros elegíveis, em sorteio exclusivo do Alpha solitário. Mostrar um aviso antes de entrar. O grupo tem cinco indivíduos da mesma espécie, em ondas de dois, dois e um líder Alpha. Os quatro auxiliares são adversários de apoio sem captura nem sorteio shiny e entram dois níveis abaixo do encontro, com mínimo 2. Anunciar essa regra no aviso. Só o líder pode ser shiny e capturado. Sem cura automática entre ondas. Conceder EXP uma vez pelo líder para evitar multiplicar o treino por cinco.
- **Raid.** Gerar um ponto opcional a cada 512 passos válidos, no máximo um ativo por vez. Usar locais acessíveis revisados manualmente, fora de portas, escadas e corredores obrigatórios. Mostrar estrelas, nível, regra de captura e risco antes da confirmação, sem revelar o brilho antes de entrar. Recusar mantém o evento. Ao aceitar, exigir dois membros aptos, espaço na equipe ou PC e uma bola se a captura for permitida. Após derrota, fuga ou conclusão, reiniciar a contagem. Sem relógio, multiplayer ou transformações.

Para raids, usar o maior nível local elegível mais 3, 5 ou 8, limitado pelo teto da campanha. Impedir espécies fora da progressão, mesmo em uma área de acesso precoce com encontros de alto nível por pesca avançada. O conjunto inicial deve incluir apenas encontros terrestres liberados, com limites de espécie e nível explícitos por ponto. Recompensa sugerida por vitória de ★ a ★★★, respectivamente, uma Super Potion, uma Hyper Potion ou um PP Up. Medir a economia antes de liberar itens renováveis no Hardcore.

## Combate, captura e apresentação

A raid usa dois aliados contra um Alpha. Começar com uma ação do chefe por turno e ataques de área compatíveis com a espécie. Testar primeiro a duração desejada de 3–6 turnos. Sem turnos extras invisíveis. Quando o HP temporário chega a zero, abrir uma etapa de captura dentro do mesmo evento, antes de encerrar a batalha. Proposta inicial de uma bola do inventário com captura garantida após vitória, com opção de recusar. Se o jogador fugir, perder ou recusar, não recebe o Pokémon. A horda e o Alpha solitário usam captura normal, com várias tentativas enquanto o alvo estiver vivo.

A [descrição oficial de Legends: Z-A](https://legends.pokemon.com/en-us/news/adventure) destaca tamanho, olhos vermelhos e força dos Alphas. Adaptar com aviso em vermelho, breve efeito de entrada, marca Alpha no resumo e indicador shiny independente. Preservar o desenho e a paleta originais. Testar escala de 112,5% só se não houver recorte ou sobreposição. A marca deve sobreviver a evolução, depósito e recarga. Não herdar por ovo. O [evento oficial de raid](https://www.pokemon.com/us/pokemon-news/challenge-cinderace-in-tera-raid-battles) inspira o ponto interativo, a liberação por progresso e as recompensas. Os números acima são próprios da hack.

## Modos e integridade do save

- **Hardcore.** Aplicar a regra do primeiro encontro por seção desde as Poké Balls de Oak, sem exceção shiny. Consultar a espécie efetiva do líder ao iniciar a primeira onda. Consumir a cota uma vez, antes do combate, e reutilizar a autorização na etapa final. A duplicata exata não consome cota e não pode ser capturada. Com cota usada ou duplicata, avisar que a luta só rende recompensa. Fugir ou perder gasta a tentativa elegível. Desmaios permanentes, limite de nível e restrições de itens continuam ativos. Se faltar um segundo aliado apto, bloquear o início da horda ou raid antes de gastar a cota.
- **Randomizer.** Aplicar `Randomizer_Species` uma única vez. Checar elegibilidade e duplicata após a troca. Se a espécie efetiva for proibida, excluir o candidato antes do sorteio. Se não houver candidatos, adiar o ponto. Não alterar a ordem global de encontros comuns.
- **Persistência.** Gravar seção, coordenadas, dificuldade e semente no save ao gerar o ponto. Derivar o mesmo indivíduo ao reabrir. Mudança de mapa, menu ou recarga de um save com o ponto ativo não altera a recompensa. Não há proteção contra restaurar saves antigos. Auditar bits reservados antes de armazenar a marca, pois o bit 0 de `BoxPokemon.unused` já indica morte no Hardcore. Não reaproveitar as flags dos treinadores.

## Implementação e critérios de aceite

A [engine de referência no GitHub](https://github.com/rh-hideout/pokeemerald-expansion/blob/master/src/battle_main.c) serve para comparar a seleção de participantes. No FireRed local, `include/constants/battle.h` limita o campo a quatro combatentes. Duas equipes de dois cabem no campo. Cinco oponentes simultâneos exigiriam redesenhar a engine. O formato 2×1 também exige validar o slot ausente, ações de área, redirecionamento, IA e fim de batalha.

1. Implementar o gerador Alpha e a marca. Em `src/pokemon.c`, preservar a identificação shiny global. Gerar a personalidade válida para o resultado sorteado antes de criar o indivíduo. Verificar com sementes fixas os dois resultados, os IVs distintos e todos os bloqueios. Simular pelo menos 100 mil alvos por faixa e publicar taxas observadas.
2. Prototipar a raid em uma área de Kanto. Testar vitória, fuga, derrota, última bola, PC cheio, troca, sono, veneno, recoil, captura e recarga. Comparar atributos antes e depois da captura. Garantir que o chefe não desapareça antes da fase de captura.
3. Implementar a horda em ondas. Adaptar `src/nuzlocke.c`, que hoje lê `gEnemyParty[0]` e calcula a autorização no início de cada batalha. Verificar a cota após cada onda, inclusive com duplicata, shiny, fuga e perda do segundo aliado. Testar Normal e Hardcore com Randomizer ligado e desligado.
4. Expandir para Johto e Hoenn somente após validar acesso a pé e retorno em cada ponto no mGBA. Registrar capturas antes e depois em 240×160, incluindo PT-BR, inglês, duplas e Alpha shiny. Medir memória, tempo de quadro e compatibilidade com saves anteriores.

## Contratos da Rota 121 — etapa 82

Depois da Liga de Kanto, fale com o morador em (29,14) na Rota 121 de Hoenn. Aceite o Alpha ou responda não para ver a oferta de raid comum de três estrelas. O próximo encontro terrestre elegível nessa rota recebe a modalidade escolhida. Repel e as regras de captura continuam valendo. O contrato não força uma raid lendária.

Volte após vencer ou capturar para receber uma Super Poção pelo Alpha ou uma Hiper Poção pela raid. A entrega bem-sucedida libera outro contrato. Se faltar espaço, o prêmio continua pendente. Fale novamente com o morador durante a busca para cancelar. O estado usa VAR_ROUTE121_CONTRACT em 0x40C8.

No mGBA, test_route121_contracts.py passou em dez cenários por idioma, incluindo recarga e repetição. test_route121_combat.py preparou o alvo e uma equipe de teste, acionou StartLandWildBattle e confirmou que derrotar o Alpha e o chefe da raid conclui o contrato mesmo sem cota de captura no Hardcore. Faltam testes específicos da captura e de mochila cheia no percurso completo.
