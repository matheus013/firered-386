# Pokémon G World — O último boletim

Proposta de dez agentes de design para a 1.0. Os três boletins e a homenagem já estão na branch. O roteiro planejado abaixo inclui alternativas ainda pendentes. O objetivo é dar ao jogador motivos para viajar, resolver problemas e usar a equipe que criou, mesmo com a Pokédex completa. A campanha das três regiões permanece prioritária.

## Disponível na etapa 79

Converse com o marinheiro à esquerda no segundo andar do estaleiro de Slateport. A missão usa os marcos disponíveis na expansão, com Kanto concluída, VAR_HOENN_STORY a partir de 19, VAR_0x40FD a partir de 3 e o administrador Rocket de Johto derrotado. Ainda falta validar esses marcos no percurso contínuo.

Leia as placas do mercado e do museu em qualquer ordem. Volte ao marinheiro e use as pistas para selecionar a frequência. Uma escolha incorreta permite repetir. A recompensa única de dois Max Repels fica pendente se faltar espaço. O teste test_last_bulletin.py passou em 13 cenários por idioma no mGBA, com saves preparados. A alternativa de raid, os outros portos e o histórico continuam pendentes.

## A primeira sessão planejada

Ao sair do porto, um marinheiro entrega um recado de Goldenrod. “A boia de Slateport voltou a transmitir. Mas a boia está aqui, desligada.” O jogador abre o último boletim com o atendente de qualquer porto participante. O texto informa a cidade, uma pista e a opção de pedir uma dica direta.

Em Slateport, duas placas mostram horários de saída e um código pintado na doca. O jogador compara o código com o boletim e identifica o barco que precisa de ajuda. Uma resposta errada revela outra pista. A seguir escolhe como ajudar.

- **Investigar com Silver.** Sintonizar a frequência certa comparando três sequências de símbolos. Cada tentativa indica quais posições estão certas. Som opcional e nenhuma prova cronometrada.
- **Proteger a doca com May.** Ativar uma raid anunciada em um ponto fixo. Vitória ou captura resolve a ocorrência. Uma derrota conserva as pistas e permite trocar de abordagem, respeitando as consequências do Hardcore.

O rádio anuncia o resultado e cita o parceiro escolhido. A outra abordagem continua disponível nas repetições. A primeira resolução libera os boletins de Olivine e Vermilion. Após os três portos, Goldenrod revela a origem do sinal e transmite uma homenagem. O jogador pode ouvir novamente os relatos concluídos.

## Escopo e decisões das dez análises

| Frente | Decisão para a 1.0 | Condição de aceite |
|---|---|---|
| 1. História | Três boletins ligados à boia falsa, um por porto. Olivine investiga um farol apagado e Vermilion identifica um cargueiro desviado. | A trama original do resgate permanece intacta. Balsa e recarga preservam a etapa. |
| 2. Acompanhantes | Protótipo opcional na Devon. O parceiro ocupa a placa anterior enquanto o jogador pisa na próxima. Alavanca de reinício. | Funciona com ícone ou sprite, inclusive após curvas. Cortar da estreia se exigir nova sala ou bloquear saída. |
| 3. Torneios | Adiar a Copa de Aluguel de três rodadas. Manter a equipe do jogador na estreia. | Antes de incluir, testar restauração integral da equipe, itens e regras de desmaio. |
| 4. Alphas e raids | Contratos no posto da Rota 121 apontam para um Alpha ou uma raid em local definido. Sem aguardar sorteio selvagem. | Concluir por vitória com cota de captura esgotada. Acesso às raids atuais preservado. |
| 5. Economia | Primeiro sucesso por porto dá escolha entre consumíveis disponíveis em Celadon. Repetições dão uma unidade comum. Homenagem única como reconhecimento. | Conferir estoque, revenda, mochila cheia e recarga. Não distribuir itens-chave ou alterar Rare Candy. |
| 6. Modos | Mostrar risco e disponibilidade de captura antes de confirmar. Pistas independentes de espécie e de áudio. | Normal e Hardcore, com e sem Randomizer, três sementes por combinação, duplicatas e cota usada. |
| 7. Exploração | Pistas visuais, sintonia e histórico do último boletim nos portos. | As duas ordens após Slateport funcionam. Sem relógio real, internet ou áudio obrigatório. |
| 8. Rivais | May e Silver reagem à escolha no desfecho. Adiar a corrida na Rota 22 até revisar conflitos com o rival. | Conferir as duas escolhas e o diálogo após sair e voltar. |
| 9. Persistência | Auditar os títulos e reservar estado de missão independente. | Testar cada combinação de títulos e impedir desbloqueio prematuro. |
| 10. Ritmo | Começar com uma ocorrência completa em Slateport. | Meta de teste com dez pessoas. Pelo menos oito encontram o objetivo em dez minutos sem guia. Ainda sem medição. |

## O que muda ao repetir

Depois do desfecho, o jogador escolhe entre duas ocorrências exibidas no balcão. Alternar porto e pista após a conclusão, sem exigir espera diária. Usar duas variantes escritas por porto. Em Olivine, por exemplo, uma pista aponta ao farol pela ordem dos flashes e outra usa as bandeiras dos barcos. O jogador pode recusar sem punição. A oferta permanece a mesma ao recarregar. Nenhum prêmio é necessário para terminar outra região.

## Ordem de implementação

1. **Títulos.** Kanto já registra FLAG_SYS_GAME_CLEAR. VAR_JOHTO_STORY e VAR_HOENN_STORY são variáveis dos pilotos. Em Hoenn_EverGrandeCity_ChampionsRoom/scripts.inc o retorno da vitória sobre Wallace remove o objeto. Verificar flags de treinadores e os finais reais antes de reservar dois bits explícitos para Johto e Hoenn. Não presumir uma terceira Liga independente. Liberar o epílogo somente com os três finais confirmados. Não alterar as raids liberadas após Kanto.
2. **Fluxo mínimo.** Criar boletim, pista, escolha e conclusão de Slateport em mapas existentes, com textos em inglês e português. Reaproveitar o atendimento nos portos. Provar em mGBA sem teleporte, inclusive com derrota e troca de abordagem.
3. **Persistência.** Registrar etapa, variante, portos concluídos e prêmio pendente. Entregar só se houver espaço e marcar o recebimento na mesma interação. Salvar e reiniciar após cada etapa. Verificar que não se perdem pistas ao viajar. Priorizar scripts e tabelas em ROM. A build da etapa 78 usou 95,24% de EWRAM e 91,02% de IWRAM. Comparar o mapa de memória após cada entrega.
4. **Ampliação.** Só após passar o teste de ritmo, adicionar Olivine, Vermilion, homenagem, contratos e variantes. Deixar as placas da Devon por último. Se faltar tempo, preservar a história e as duas formas de resolução antes de acrescentar atividades opcionais.
5. **Aceite.** Jogar desde Pallet no mesmo save, concluir os três finais, resolver os boletins sem capturar, repetir uma ocorrência por outra via e carregar novamente. Testes isolados de scripts não substituem esse percurso.

## Etapa 80 — Farol de Olivine

Após resolver a investigação de Slateport e curar Ampharos, converse no primeiro andar do farol. Consulte a pista no segundo e transmita o sinal na ordem inversa no terceiro. O prêmio único é de dois Full Heals. A etapa anterior agora encaminha o jogador a Olivine.

Os testes isolados test_olivine_bulletin.py e test_last_bulletin.py passaram em inglês e português, 13 casos por missão e idioma. A verificação inclui respostas incorretas, recarga e retomada do prêmio pendente. O percurso contínuo de Pallet ainda precisa chegar ao farol. A ordem é fixa nesta versão. A etapa 82 acrescenta combate em Slateport e contratos na Rota 121.

## Etapa 81 — Vermilion e Goldenrod

Com Slateport e Olivine concluídos, leia a placa do porto em Vermilion (34,18), ouça o senhor (17,9) e volte à placa para identificar o cargueiro. Após o resgate, fale com o guia no primeiro andar da torre de rádio de Goldenrod. A homenagem pode ser ouvida novamente. O PP Max é entregue uma vez e continua disponível se a mochila estiver cheia.

A sequência implementada é linear. O encerramento dos três portos segue linear. A escolha entre investigar e lutar foi acrescentada na etapa 82. O acesso usa os marcos da expansão descritos na etapa 79. A validação da narrativa completa desde Pallet permanece pendente.

## Etapa 82 — Defender o cais

Após aceitar a investigação no segundo andar do estaleiro de Slateport e antes de resolver o boletim, fale com o marinheiro na praia (37,41). May avisa sobre um Sharpedo de nível 80. Recusar permite seguir pelas pistas do mercado e do museu. Derrotar ou capturar o alvo deixa a recompensa disponível no estaleiro. A luta usa o encontro roteirizado comum. Não há bônus de raid nesse confronto.

As duas alternativas compartilham a mesma recompensa de dois Max Repels e o mesmo acesso a Olivine. Para combates repetíveis, consulte os [contratos da Rota 121](RAIDS_HORDAS_ALPHA.md).

## Etapa 83

### Uma carta de Olivine

Após transmitir a vitória de Hoenn no quinto andar da torre de rádio de Goldenrod, fale com os auxiliares de Elm em New Bark e de Birch em Littleroot. Você pode visitar os dois em qualquer ordem. O auxiliar de Elm mantém as etapas iniciais de Johto, incluindo as entregas anteriores. Os relatos mostram a viagem de um marinheiro e a luz que sua filha manteve acesa em Olivine.

Volte ao terminal na Sala da Fama de Hoenn para homenagear os faroleiros ou os marinheiros. Recusar as duas opções deixa a decisão para outra visita. A escolha aceita fica registrada e pode ser relida. O guia no primeiro andar da torre indica a próxima parada e orienta sobre os portos depois da dedicatória. Quem já terminou os três boletins pode recusar a reprise para consultar a pista de um relatório pendente.

Os relatórios ficam em VAR_REGIONAL_REPORTS. Os valores 0, 1, 2 e 3 indicam nenhum relato, só Johto, só Hoenn e ambos. Os valores 4 e 5 registram as dedicatórias ao farol e aos marinheiros. A história anterior e o acesso aos boletins permanecem independentes.

### Puzzle de parceria na Devon

Após vencer a Liga de Kanto, fale com o cientista no segundo andar da Devon em Rustboro. Escolha um acompanhante na primeira posição e evite deixar um ovo à frente. A última fila tem três sensores. Aproxime-se do assento esquerdo pela esquerda e dos assentos direito e central pela direita, nessa ordem. Um sinal confirma quando o jogador e o acompanhante ocupam o par correto de posições.

O cientista pode explicar a próxima etapa ou reiniciar o puzzle. Volte a ele após acionar os três sensores para receber um Rare Candy uma única vez. Se faltar espaço, libere um lugar e volte. É um desafio opcional.
