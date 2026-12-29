# Etapa 109 · Interfaces secundárias e tradução

A [issue 71](https://github.com/matheus013/pokemon-g-world/issues/71) cobre os rótulos identificados na etapa anterior e testes pontuais. A [issue 72](https://github.com/matheus013/pokemon-g-world/issues/72) registra os limites de validação integral.

## Entregas

- O cartão mostra TREINADOR, INSÍGNIAS, NOME e ID. O armazenamento usa DADOS, EQUIPE e FECHAR CAIXA. Títulos padrão como BOX1 aparecem como CAIXA 1 em português. A gravação mantém os nomes originais. A comparação com o padrão usa o número da caixa.
- O teclado e o Easy Chat receberam botões em português. A frase do perfil foi encurtada após observar corte na margem direita. O cassino mostra SALDO e GANHO.
- O Easy Chat usava um deslocamento de memória do GBA para alcançar a memória de sprites. A rotina passou a usar OAM diretamente. No PC, Easy Chat e correio agora liberam o quadro enquanto aguardam a transferência gráfica. Antes do ajuste, o Easy Chat causava falha de acesso e, após a primeira correção, travava na inicialização.
- O catálogo de 12.246 chaves tem 10.761 substituições verificadas na ROM e 1.485 entradas classificadas sem substituição global. A revisão em contexto continua aberta. As estimativas históricas do projeto não representam a fração de telas executadas.

## Evidências da build

| Bateria | Resultado |
|---|---|
| mGBA | 12 cenários em inglês e PT-BR. Ajuda, perfil, nome, cartão, Teachy TV, caixas, correio, cassino, retorno sem parceiro, Hall da Fama, Fame Checker e créditos. |
| Regressão visual | Seis comparações antes/depois em PT-BR. As seis imagens equivalentes em inglês permaneceram idênticas. |
| PC instrumentado | Sete cenários × dois idiomas × dois filtros em cada sistema. Cartão, armazenamento, nome, perfil, correio, cassino e retorno sem parceiro. Duas recargas extras do perfil por sistema, em processos novos com save isolado. Os 30 pares Windows/Linux coincidiram em RGB a 1280 × 720. |
| Produção | Seis casos por plataforma nativa para inicialização, modos e save. Verificação de 4.814 campos e testes do início e das Opções no GBA. |
| Controle | Controle Xbox 360 detectado no índice 0 do Windows. XInput registrou as quatro direções, A, X, LB, RB, Start e Back. A leitura do controle foi separada das capturas por entradas programadas. |

Os cenários de link chamam Pokémon Jump, Dodrio Berry Picking e Berry Crush sem parceiro e verificam o retorno para o callback esperado. Não houve sessão multijogador. No PC o teste de perfil salva as palavras de 12 caracteres, verifica os identificadores ao recarregar e compara a tela. Os filtros foram testados via SDL com vídeo dummy. Os resultados não certificam GPU física, campanha completa ou todas as combinações de interface.

## Reprodução

Em games/super-fire-red, use os scripts de teste com as dependências de build configuradas.

- scripts/test_help_chat_ui.py roda no mGBA em cópia descartável e aceita os nomes dos cenários como argumentos.
- scripts/test_native_ui.py --platform windows --prepare vincula o teste aos objetos da build. Execute sem --prepare no Windows. Repita com linux para o outro alvo.
- scripts/test_localization.py, scripts/test_ui_layout.py, scripts/test_settings_ui.py e scripts/test_native.py verificam a build de referência.
- scripts/gallery_ui109.py recebe a pasta local com before e help-chat. As imagens nativas vêm de output/native-encounters. O script rejeita quadros vazios, regressões nos seis exemplos em inglês e pares sem mudança nos casos esperados.

SHA-256 da ROM que originou as builds de Windows e Linux

    b24dcc3c13c24fbc29888c7ead680cd344c3ae64561d2faad9a3666f1aec0f15
