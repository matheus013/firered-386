# Criação inteligente e treino de raid

## Como preparar um Pokémon

Use o PC do Centro e escolha **Treino de raid**. O cientista foi retirado de 46 Centros e do saguão da Torre de Ecruteak. No Normal, EVs ficam disponíveis desde o início e os demais treinos após a Liga de Kanto. No Hardcore, o treino avançado fica disponível desde o início. Ovos, Pokémon mortos e parceiros acima do teto não participam. A confirmação mostra o custo e a quantidade na Bolsa. B cancela. O treino não restaura HP.

| Item de raid | Efeito no PC |
|---|---|
| Kit EV | Até 84 EVs adicionados por kit, arredondando o custo para cima por confirmação. Diminuir é grátis. |
| Menta Raid | Muda a natureza efetiva sem mudar a personalidade ou a natureza transmitida ao ovo. |
| Tampa IV | Treina um atributo. Direita ou R seleciona 31, esquerda permite zero em Ataque ou Velocidade, L recupera o valor de nascimento. |
| Tampa Ouro | Se disponível, substitui as tampas individuais quando dois ou mais atributos mudam juntos. |
| Cáps. Hab. | Alterna entre duas habilidades normais distintas. Uma espécie com habilidade única não gasta a cápsula. |

**Drops.** Vitória ou captura de raid concede uma unidade. Nas raids de uma e duas estrelas, kit, menta, tampa comum e cápsula têm chances aproximadamente iguais. Nas de três estrelas há cerca de 10% de Tampa Ouro, com o restante dividido entre os quatro itens. A lendária sempre dá a dourada. Não há esses cinco itens nas lojas. Fuga, recusa, derrota, horda ou Alpha solo não dão o prêmio. Se a Bolsa não comportar o drop, ele é enviado ao PC. Se os dois estiverem cheios, o jogo informa a falta de espaço e a recompensa se perde.

**EVs.** Vitaminas funcionam até 252 por atributo e 510 no conjunto. Pomeg, Kelpsy, Qualot, Hondew, Grepa e Tamato zeram respectivamente HP, Ataque, Defesa, Ataque Especial, Defesa Especial e Velocidade. No Hardcore ou após a Liga, Lax Incense na Bolsa bloqueia EVs de batalha. Equipe a última cópia para liberar o time ou equipe uma cópia no Pokémon que deve continuar ganhando.

## Como conseguir 6×31 naturais

A criação inteligente abre após a Liga no Normal e após o início das regras de captura no Hardcore. Use pais compatíveis e fale com o atendente na creche. A Rota 5 e as filiais que usam o mesmo atendimento aceitam casais quando o sistema está desbloqueado. O atendimento da Ilha 4 também reconhece a nova regra. No Hardcore aceitar o ovo consome a oportunidade da área. Recusar não consome a cota.

| Equipado nos pais | Herança |
|---|---|
| Sem direcionamento de IVs | Três atributos herdados de pais aleatórios. |
| Vitamina | Fixa o valor exato do portador no atributo correspondente, inclusive zero. Cinco atributos são herdados, deixando o mais fraco sem trava para sorteio. Se ambos travarem o mesmo atributo, prevalece o primeiro pai. |
| Macho Brace | Combina o melhor IV natural de cada atributo dos dois pais. A vitamina do outro pai tem prioridade sobre o melhor valor. |
| Everstone | Transmite a natureza de nascimento do portador. Pode combinar com o Macho Brace do parceiro. |

HP Up, Protein, Iron, Carbos, Calcium e Zinc correspondem a HP, Ataque, Defesa, Velocidade, Ataque Especial e Defesa Especial. O quinto andar de Celadon oferece Macho Brace, Everstone e Lax Incense. Os itens de criação permanecem equipados e os pais não são consumidos.

Exemplo de combinação com Macho Brace, na ordem da tabela de vitaminas. Um pai com 31/31/12/31/18/17 e outro com 20/16/31/18/31/31 cobrem os seis atributos. A partir desse ponto o casal precisa de **3.600 segundos ativos por ovo perfeito**. O atendente informa os minutos restantes. Sem a combinação garantida, um sorteio que completaria 6×31 tem um atributo livre sorteado novamente entre 0 e 30. Trocar os pais ou retirar o ovo reinicia o contador. Um Pokémon treinado com tampas mantém os IVs naturais para reprodução e Hidden Power. É possível preparar um combatente antes da hora completa, sem obter um reprodutor perfeito.

No PC o tempo usa o relógio do sistema durante a partida, mesmo em 10×. No GBA são 60 quadros por segundo contado. Um emulador externo acelerado pode encurtar o tempo real. O contador pausa após um minuto sem novos comandos. A eclosão de ovos da criação inteligente leva 128 passos, ou 64 com um parceiro ativo de Flame Body. A espera pela produção é separada da eclosão.

## Evidências e limites

- O mGBA verificou o limite 3.599/3.600 com tempo pré-carregado, gravação e nova instância, inatividade, herança, cotas e os limites de passos. O teste de relógio compilou a rotina de produção com tempo simulado a 1× e 10×. Não foi uma sessão física de uma hora.
- Os testes do terminal começaram em Viridian com equipe e recursos preparados. Passaram em EN e PT-BR, Normal e Hardcore, com confirmação, cancelamento, reabertura, IVs naturais preservados e verificação de curas. As rotinas de EV foram testadas isoladamente. O uso manual de todas as berries na Bolsa ainda precisa de inspeção.
- Combates preparados em Kanto, Johto e Hoenn cobriram vitória, captura e fuga. Os testes de Windows e Linux cobrem inicialização, Pokédex, modos, importação e gravação. A validação de criação e treino no jogo foi no mGBA.
- O [plano de balanceamento](BALANCEAMENTO_REGIOES.md) descreve a próxima fase. Os níveis de líderes e as equipes da campanha permanecem iguais nesta entrega.
