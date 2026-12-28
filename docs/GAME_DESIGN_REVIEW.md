# Revisão de game design do Super FireRed

Cinco revisores analisaram código, mapas, dados e textos. A classificação considera a consequência se o cenário ocorrer. A coluna de evidência distingue o que o código demonstra do que precisa de teste. Os testes de navegação da expansão não validam estes cenários.

| Criticidade | Quantidade | Critério |
|---|---:|---|
| P0 | 0 | Bloqueio inevitável ou corrupção de save demonstrada |
| P1 | 6 | Regra central quebrada, decisão irreversível sem aviso, acesso inválido ou risco grave de progressão |
| P2 | 21 | Orientação, coerência ou sistema incompleto com alternativa |
| P3 | 6 | Conveniência, apresentação ou refinamento tático |

## P1 · Prioridade alta

| ID | Ponto de melhoria | Evidência |
|---|---|---|
| [HC01](review-hardcore.md) | Aplicar a cota de três curas nos 25 Centros novos sem perder contadores antigos. | Confirmado. Há 44 Centros e 32 posições de save. |
| [CO01](review-collection.md) | Limitar a busca de habitats de pesca a dez entradas. | Sem BUGFIX, consulta até 12. O padrão de config.mk é MODERN=0. |
| [UX01](review-ux.md) | Explicar a cota antes de confirmar o Hardcore. | Omissão no texto da escolha permanente. |
| [HC02](review-hardcore.md) | Distinguir HP real de bloqueio por nível ao processar veneno. | Risco de perda permanente. Reproduzir com captura envenenada acima do teto. |
| [GEO-01](review-world.md) | Permitir recuar do resgate de Birch com equipe e caixas lotadas. | Falha de entrega com saídas restritas. Verificar escapes alternativos. |
| [GEO-02](review-world.md) | Conferir o resultado da batalha antes de concluir o resgate. | O script não diferencia fuga. Verificar o retorno da engine. |

## P2 · Prioridade média

| Área e relatório | Pontos de melhoria |
|---|---|
| [Hardcore](review-hardcore.md) | HC03 levar o editor aos novos Centros. HC04 distinguir morte e bloqueio temporário na equipe. HC05 mostrar se a captura da área ainda está disponível. |
| [Exploração](review-world.md) | GEO-03 ensinar como voltar do mergulho. GEO-04 alinhar a placa e o acesso à casa do Sr. Pokémon. GEO-05 reconhecer a chegada ao topo do Sky Pillar. GEO-06 mostrar os dois destinos juntos no porto. GEO-07 avisar que o inicial de nível 5 pode ir ao PC antes do combate de nível 84. |
| [Interface](review-ux.md) | UX02 limpar o aviso de inelegibilidade ao mudar de Pokémon. UX03 remover a confirmação anterior quando o contexto mudar. UX04 começar o editor em EVs quando Natureza estiver bloqueada. UX05 dar precedência ao cancelamento se A e B forem pressionados juntos. |
| [Coleção](review-collection.md) | CO02 refletir a semente e os bloqueios na Pokédex. CO03 incluir habitats fixos do trio de Johto. CO04 medir a renda de pepitas do Meowth. CO05 concluir o catálogo de Celadon após a Liga. |
| [Combate](review-combat.md) | C1 compatibilizar itens e golpes após randomização. C2 preservar opções de suporte em duplas. C3 medir repetição de Protect e Detect. C4 avaliar conhecimento de habilidades ocultas pela IA. C5 definir progressão regional após a Liga. |

## P3 · Prioridade baixa

| ID | Ponto de melhoria |
|---|---|
| [HC06](review-hardcore.md) | Explicitar exceções à cota e os limites do desafio voluntário. |
| [GEO-08](review-world.md) | Comparar os três iniciais na mesma lista. |
| [UX06](review-ux.md) | Permitir repetição ao segurar o controle no ajuste fino. |
| [UX07](review-ux.md) | Esclarecer a exceção de presentes em português. |
| [CO06](review-collection.md) | Alinhar os sons de campo aos encontros possíveis. |
| [C6](review-combat.md) | Considerar dano ao parceiro no desempate da IA. |

## Ordem sugerida

1. Reproduzir HC02 e GEO-01 com cópias de saves. Elevar a P0 se houver perda irreversível indevida ou bloqueio sem saída.
2. Corrigir CO01, testar migração de HC01 e comunicar a regra em UX01 antes de distribuir um build. Validar GEO-02 com vitória, captura, derrota e fuga.
3. Tratar orientação, interface e consistência de dados. Manter alterações de times, economia e curva de níveis para a fase de balanceamento.

Cada relatório vinculado traz referências aos arquivos e um teste de aceite por item. A lista cobre os achados desta rodada e não certifica a campanha completa.
