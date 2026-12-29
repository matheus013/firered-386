# Hoenn · O sinal do navio

O arco opcional usa o diário do capitão para rastrear um falso chamado de socorro. A missão não altera os marcadores da campanha, das equipes rivais ou das capturas. Em caso de dúvida, fale novamente com o técnico de New Mauville ou com os investigadores encontrados pelo caminho.

| Etapa gravada em `VAR_0x40CC` | Ação |
|---|---|
| 0 → 1 | Entre em New Mauville pela Rota 110 e fale com o técnico no interior da usina. |
| 1 → 2 | No navio abandonado da Rota 108, procure o marinheiro na cabine do capitão, à esquerda no convés. |
| 2 → 3 | Visite a pesquisadora da Rota 125, na sala interna de maré alta ou na sala de gelo de maré baixa em Shoal Cave. Uma das duas basta. |
| 3 → 4 | Fale com o montanhista na última câmara de Terra Cave, na Rota 113. |
| 4 → 5 | Mergulhe na Rota 127, entre em Marine Cave e encontre o marinheiro na câmara final. |
| 5 → 6 | Volte ao técnico para receber cinco Dive Balls. Se não houver espaço, o técnico aguarda até ser possível entregar as cinco. |

O navio tem doze registros opcionais no convés, corredores, cabines e passagens inundadas. O último fica na sala oculta, após o mergulho. Os registros podem ser lidos fora de ordem e não alteram o estado da investigação. Outras nove pranchetas descrevem acessos na usina e nas cavernas.

## Verificações pontuais

Os testes em `games/super-fire-red/scripts` usam compilações descartáveis do GBA no mGBA. Cada cenário inicia com uma posição preparada. Os comandos de exemplo pressupõem a execução no diretório do jogo.

- `python3 -B scripts/test_distress_call.py /tmp/sea101` passou em 14 casos em inglês e outros 14 com `--ptbr`. Incluem visitas fora de ordem, as duas variantes de Shoal, pagamento, reabertura do save sem prêmio duplicado e limite de 999 Dive Balls.
- `python3 -B scripts/test_hoenn_wreck.py /tmp/sea101` passou nas 11 travessias após a colocação das pranchetas, inclusive o mergulho em direção ao andar oculto.
- `python3 -B scripts/test_sea_notes.py /tmp/sea101` passou nas 21 leituras em inglês e nas 21 com `--ptbr`. O teste verifica a abertura de uma interação, o retorno ao controle do personagem e a preservação do estado da missão.

Esses testes não representam um percurso contínuo da usina até o navio e as cavernas. O teste de recarga usa um save feito imediatamente após o pagamento.
