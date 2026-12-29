> Histórico da proposta inicial. Consulte as [regras implementadas](CRIACAO_E_TREINO.md) e o [plano atualizado](BALANCEAMENTO_REGIOES.md).

# Kanto e preparação competitiva

Proposta para o ciclo de balanceamento. Os números abaixo são hipóteses para teste. O jogo ainda usa a curva e o editor atuais.

## Da primeira captura à Liga

Kanto no Normal deve aceitar uma equipe de favoritos, sem exigir criação, Nature ideal ou treino deliberado. A referência de dificuldade é FireRed. Duplas, seis Pokémon por líder, IVs perfeitos e EVs completos desde Brock juntos tornam essa meta difícil. Recomenda-se abrir exceção nas equipes de Kanto. Manter a primeira luta individual e as duplas seguintes. Testar 2, 3, 3, 4, 4, 4, 5 e 6 integrantes nos ginásios. Se for indispensável manter seis, comparar com seis sem EVs e com cobertura limitada antes de escolher. No Hardcore, manter morte permanente, limite de capturas e curas, sem aumentar artificialmente os níveis.

| Marco | Teto proposto | Objetivo |
|---|---|---|
| Brock, Misty, Surge e Erika | 14, 21, 24, 29 | Tipos e alvos em duplas. Evitar cobertura perfeita contra os iniciais. |
| Koga e Sabrina | 43 em ambos | Manter livre a ordem. Distribuir Rocket, rival e rotas para cobrir o salto desde Erika. |
| Blaine e Giovanni | 47 e 50 | Introduzir proteção e controle de velocidade. |
| Liga e campeão | 54, 56, 58, 60, 63 | Uma única passagem sem treino entre salas. Verificar o teto durante a sequência. |
| Primeira região extra | 65 a 79, Liga 80 a 84 | Equipes competitivas desde o primeiro ginásio, com preparação garantida antes dele. |
| Segunda região extra | 85 a 92, Liga 93 a 97 | Sinergias completas, trocas, clima e respostas a estratégias dominantes. |
| Revanches finais | 100 | Equipes completas e especializadas. |

Se o jogador puder alternar regiões, calcular a força pelo total de insígnias e Ligas extras concluídas. Evitar contar a mesma insígnia duas vezes ou obrigar uma ordem geográfica. Revisar a liberação de nível 100 em src/nuzlocke.c, a experiência compartilhada, os encontros e os itens antes de mudar treinadores. Rare Candy sempre respeita o teto. O Randomizer mantém as faixas e exige validação própria.

## Primeira equipe competitiva sem repetir Kanto

Após a Liga de Kanto, entregar um passe no laboratório de Oak. O primeiro exercício usa o próprio inicial. Mostrar a projeção dos atributos antes e depois, permitir voltar atrás e liberar recursos para seis integrantes antes do próximo desafio obrigatório. Acesso também pela rede de PCs dos Centros. A viagem à Ilha 4 não deve ser obrigatória para treinar um Pokémon capturado.

- **EVs**. Inscrever até seis Pokémon vivos por sessão. Escolher um atributo e vencer uma dupla temática rende 84 EVs por inscrito, sem experiência, dinheiro ou cura persistente. Três vitórias atingem 252. Treino de precisão em blocos de 4, remoção gratuita por atributo e limites de 252 e 510. Oferecer bloqueio dos EVs incidentais, inclusive pelo Exp. Share. Mostrar total e ganho real antes de consumir qualquer recurso.
- **Nature**. Uma horta fornece as 25 mentas por efeito, com primeira colheita gratuita e reposição por contratos. Aplicar o modificador apenas em batalha e nos atributos exibidos. Exibir Nature original e efeito ativo. A criação usa a original.
- **IVs**. Treinamento especial com tampas comuns para um atributo e douradas para o conjunto. Escolha explícita para preservar ou treinar a zero Ataque e Velocidade. Não reescrever IVs de nascimento, PID, habilidade, shiny ou Hidden Power. O mesmo método vale para iniciais, lendários, Alphas e espécies sem ovos. Confirmar espaço no save, persistência na Box e compatibilidade de troca antes da implementação.
- **Criação**. Na Ilha 4, um casal compatível gera um ovo garantido, prévia de espécie e Nature, eclosão em 128 passos e Everstone transmitindo a Nature do portador. Prototipar herança do maior IV natural dos pais por atributo. Permitir preservar o zero de um dos pais. A criação continua útil por espécie, herança e golpes de ovo. Não exigir descartes sucessivos.
- **Economia**. Primeiro time gratuito. Depois, contratos repetíveis de Alpha e raid dão escolha entre menta, tampa ou sessão. Testar compra de sessão por ₽5.000 em Celadon, Goldenrod e Lilycove, sem revenda. Seis sessões pagas custam ₽30.000 para dois atributos em seis Pokémon com o mesmo plano. Todas as alternativas devem funcionar offline e sem relógio real. Evitar que a compra de itens de progressão permita pular missões.
- **Hardcore**. Liberar substitutos do editor após o Parcel, sem consumo de curas ou ressurreição. Treino em simulação sem XP, dinheiro, itens ou alteração de HP. Bloquear mortos. Limitar a um ovo por creche, consumindo a captura local ao aceitar, com aviso prévio. Não permitir que recusar e pedir outro role novamente os atributos.

## Critérios para retirar o NPC

1. Validar uma campanha de Kanto com cada inicial, sem criação, sem editor, sem farming obrigatório e sem exigir uma captura rara. Medir derrotas e diferença de nível antes de cada líder.
2. Montar uma equipe competitiva variada em até 30 minutos após a Liga. Cronometrar também um substituto em até 5 minutos depois dos desbloqueios. Verificar 252/252/4, spreads defensivos e zero Velocidade.
3. Demonstrar ida e volta pela Box, salvamento, troca e reprodução preservando os dados naturais e os efeitos de treino. Medir o impacto em Hidden Power e nos cálculos da IA.
4. Repetir a preparação com Hardcore, incluindo um morto e uma área já utilizada. Validar os limites de captura e curas.
5. Só então retirar o NPC. Manter a tela de consulta de atributos e o resumo do treino. Repetir nos alvos GBA e PC nativo.
