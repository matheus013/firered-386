# Duas instâncias e link · issue 72

## Resultado

Duas instâncias de G World abriram uma sessão pelo cabo virtual do mGBA, receberam o registro de ambos os jogadores e encerraram a conexão por Select. A primeira execução usa o diagnóstico interno do jogo. A segunda começa no segundo andar do Centro Pokémon de Viridian. Os dois jogadores falam com o atendente, salvam, entram na sala, sentam, trocam Pokémon, saem pela porta e voltam a caminhar no Centro. O adaptador sem fio fica fora da cobertura.

| Momento | Instância 1 | Instância 2 | Verificação |
|---|---|---|---|
| Quadros 70 e 170 | 0x368 | 0x349 | Duas identidades, mestre e cliente distintos, conexão ativa, nenhum bit de erro, nomes A e B recebidos por ambos |
| Quadro 180 | Select | Select | Solicitação de saída pelo diagnóstico |
| Quadros 190 e 220 | 0 | 0 | Estado da conexão e indicador de jogador remoto zerados nos dois lados |

Amostra de referência da ROM GBA com SHA-256 d0aa8357922962d3b284bfa7bede856df80c98fdd87dd2d95b439cf3f75ff8cd. O teste imprime o identificador da ROM a cada execução. Os valores de status exatos podem variar em bits transitórios. Os critérios de aceite usam os campos de games/super-fire-red/include/link.h.

## Como repetir

Em Linux, com GCC, libmgba-dev 0.10.2, Python 3 e arm-none-eabi-nm, entre em games/super-fire-red. Aponte para a pasta com pokefirered.gba e pokefirered.elf gerados na mesma compilação.

~~~sh
python3 scripts/test_link72.py --build "$(cat output/hack-build-path.txt)"
~~~

O script compila apenas um programa de teste do computador em uma pasta temporária. O código em scripts/link72_smoke.c usa o modo SIO_MULTI da libmgba com duas instâncias sincronizadas. Os nomes A e B e o endereço de LinkTestScreen entram na RAM de teste. A ROM permanece intacta. As estruturas recebidas e os indicadores de conexão são lidos diretamente. O teste não grava nos saves do jogador. A interface de sincronização depende dos cabeçalhos internos do mGBA e deve ser revalidada se a versão mudar.

## Troca em duas equipes descartáveis

Para a segunda execução, usar o save de teste local da Rota 4. A leitura considera o setor de equipe mais recente de um save válido de 128 KiB da região de Kanto. Os primeiros quatro Pokémon devem estar saudáveis, distintos e aptos para troca. O modo de teste usa duas duplas de Pokémon desse mesmo save. Ele cria jogos temporários em RAM com nomes A e B, posiciona os dois em (10,4), libera a Pokédex, seleciona PT-BR e prepara as equipes. A partir do quadro zero, toda progressão ocorre por botões. Não altera o arquivo de origem.

~~~sh
python3 scripts/test_link72.py --build "$(cat output/hack-build-path.txt)" --trade-save ../../output/route480.sav --captures ../../output/link72
~~~

| Quadro | Resultado observado |
|---|---|
| 100 | Diálogo em português com o atendente do clube |
| 1200 | Dois participantes conectados na entrada da sala |
| 1840 | Depois de caminhar até os assentos, cada jogador vê a equipe do outro. Wartortle no primeiro slot de A e Butterfree no de B |
| 5200 | Depois de confirmar, assistir à animação e passar pelo salvamento, Butterfree está com A e Wartortle com B |
| 5600 e 6000 | Voltar devolve os jogadores à sala. Os dois caminham até a saída e confirmam o encerramento |
| 6700 e 7100 | Estado do link e parceiro remoto zerados, CB2_Overworld ativo nos dois lados. Ao pressionar para baixo, ambos passam de (9,4) para (9,6) no segundo andar do Centro de Viridian |

O teste confere os identificadores de personalidade e treinador original nos dois primeiros registros de cada equipe gravada na memória flash de 128 KiB. Os dois arquivos de teste são temporários. As imagens opcionais de antes e depois permanecem na pasta indicada. A leitura da flash não constitui carregamento de campanha após reinício.

## O que exige outro ambiente

- **Cabo no GBA.** Repetir em inglês e recarregar ambos os jogos após reiniciar. Conferir espécie, treinador original e equipe antes e depois. Repetir com cancelamento antes da confirmação e desconexão durante o lobby.
- **Jogos sem fio.** O cabo em SIO_MULTI não oferece a rede RFU dos minijogos. O teste de retorno sem parceiro da etapa 109 continua útil. Pokémon Jump, Dodrio Berry Picking e Berry Crush exigem duas estações compatíveis com RFU para validar a partida, resultados, cancelamento e retorno.
- **PC nativo.** O código em games/super-fire-red/native/port.patch retorna falso em IsWirelessAdapterConnected no alvo PORTABLE e impede iniciar a tarefa da Union Room. A nova sessão TCP conecta diretamente os minijogos no PC. Não implementa a Union Room, trocas, batalhas ou comunicação com um GBA.

A [issue 72](https://github.com/matheus013/pokemon-g-world/issues/72) mantém esses critérios separados do teste de cabo e da troca em Viridian.

## LAN

### Como jogar em dois PCs

1. Use a mesma build em dois computadores de confiança na mesma rede Wi-Fi ou Ethernet. Salve no mapa antes de começar. Evite expor a porta TCP 38672 à internet. A sessão não tem autenticação nem criptografia.
2. No Windows abra `Jogar-LAN.cmd` ao lado do executável. Escolha H no anfitrião e E no convidado. Cada jogador informa o IPv4 do outro. No Linux execute `GW_LAN=host GW_LAN_PEER=192.168.1.21 ./pokemon-g-world` no anfitrião e `GW_LAN=192.168.1.20 ./pokemon-g-world` no convidado, substituindo os endereços pelos IPs reais.
3. Entre no mapa sem diálogo ou menu aberto. Use a mesma tecla nos dois PCs, primeiro no anfitrião. Ele aguarda até 15 segundos. A tela pode ficar parada durante essa espera. O convidado deve entrar dentro desse intervalo.

| Tecla | Atividade | Requisito de cada jogador |
|---|---|---|
| F8 | Pokémon Jump | Pokémon elegível no primeiro lugar da equipe |
| F9 | Dodrio Berry Picking | Dodrio no primeiro lugar |
| F10 | Berry Crush | Porta-frutas e ao menos uma fruta |

Cada jogador é identificado por P1 ou P2. Para evitar gravar um destino de retorno inválido, a sala direta ignora o salvamento automático do Clube de Cabo. Salve manualmente depois de voltar ao mapa. Em uma queda de conexão durante a partida, o jogo avisa e encerra o processo após a falha de comunicação. Alterações desde o último save são perdidas. O limite de espera de cada troca é de três segundos. Use 1× nos dois PCs.

### Evidência da etapa 111

A ROM de referência tem SHA-256 `d0aa8357922962d3b284bfa7bede856df80c98fdd87dd2d95b439cf3f75ff8cd`. Os três jogos foram exercitados com dois processos no Windows e depois dois no Linux, no mesmo computador, em TCP local. O teste usa cópias descartáveis de um save de QA com a equipe e a bolsa preparadas. Seleciona a modalidade automaticamente no mapa, envia comandos e verifica o encerramento sincronizado e o retorno dos dois participantes. Não comprova funcionamento em dois computadores físicos ou navegação por controle.

Execute na pasta games/super-fire-red, substituindo o caminho do save. Use uma pasta de saída descartável por teste.

```sh
python3 scripts/test_native_lan.py output/pc/linux/pokemon-g-world /caminho/qa.sav 1 3000 output/qa-jump
python3 scripts/test_native_lan.py output/pc/linux/pokemon-g-world /caminho/qa.sav 2 5000 output/qa-dodrio
python3 scripts/test_native_lan.py output/pc/linux/pokemon-g-world /caminho/qa.sav 3 4000 output/qa-crush
```

Nos dois sistemas, os três pares encerraram as partidas e executaram o retorno ao mapa. As duas builds passaram também nos seis testes de inicialização, modos e save e nas verificações de Pokédex EN e PT-BR. Ao acrescentar `--drop` ao comando de Pokémon Jump, o convidado encerra no quadro 1.600. O anfitrião fecha por desconexão e as duas cópias de save permanecem idênticas às preparadas. O teste não cobre reconexão automática.

As capturas LAN da galeria usam a execução Linux anterior ao ajuste de leitura de variáveis de ambiente no Windows.

## Revisão 130

O depurador localizou o aviso de destino nulo em EraseMessage. A confirmação já removia a janela Sim/Não em Menu_ProcessInputNoWrapClearOnChoose. A remoção duplicada saiu de pokemon_jump.c. O teste agora falha se a mensagem de CpuFastSet retornar. Repetimos os três minijogos no Windows e Linux, com retorno ao mapa, além da interrupção do convidado em Jump. Foram usados dois processos locais por plataforma.
