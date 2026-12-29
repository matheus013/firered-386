# Duas instâncias e link · issue 72

## Resultado

Duas instâncias de G World abriram uma sessão pelo cabo virtual do mGBA, receberam o registro de ambos os jogadores e encerraram a conexão por Select. A primeira execução usa o diagnóstico interno do jogo. A segunda entra no menu de troca sobre essa conexão. O teste pula a recepcionista. A troca passa pelo código real de comunicação e salvamento do jogo. O retorno controlável ao mapa de campanha e o adaptador sem fio ficam fora da cobertura.

| Momento | Instância 1 | Instância 2 | Verificação |
|---|---|---|---|
| Quadros 70 e 170 | 0x368 | 0x349 | Duas identidades, mestre e cliente distintos, conexão ativa, nenhum bit de erro, nomes A e B recebidos por ambos |
| Quadro 180 | Select | Select | Solicitação de saída pelo diagnóstico |
| Quadros 190 e 220 | 0 | 0 | Estado da conexão e indicador de jogador remoto zerados nos dois lados |

Amostra de referência da ROM GBA com SHA-256 79cd9b9563b1a209623159672fe29714fb5673e1bf08f69017bb93f74b6d016e. O teste imprime o identificador da ROM a cada execução. Os valores de status exatos podem variar em bits transitórios. Os critérios de aceite usam os campos de games/super-fire-red/include/link.h.

## Como repetir

Em Linux, com GCC, libmgba-dev 0.10.2, Python 3 e arm-none-eabi-nm, entre em games/super-fire-red. Aponte para a pasta com pokefirered.gba e pokefirered.elf gerados na mesma compilação.

~~~sh
python3 scripts/test_link72.py --build "$(cat output/hack-build-path.txt)"
~~~

O script compila apenas um programa de teste do computador em uma pasta temporária. O código em scripts/link72_smoke.c usa o modo SIO_MULTI da libmgba com duas instâncias sincronizadas. Os nomes A e B e o endereço de LinkTestScreen entram na RAM de teste. A ROM permanece intacta. As estruturas recebidas e os indicadores de conexão são lidos diretamente. O teste não grava nos saves do jogador. A interface de sincronização depende dos cabeçalhos internos do mGBA e deve ser revalidada se a versão mudar.

## Troca em duas equipes descartáveis

Para a segunda execução, usar o save de teste local da Rota 4. A leitura considera o setor de equipe mais recente de um save válido de 128 KiB da região de Kanto. Os primeiros quatro Pokémon devem estar saudáveis, distintos e aptos para troca. O modo de teste usa duas duplas de Pokémon desse mesmo save. Ele cria nomes de jogadores A e B em RAM. Não altera o arquivo de origem.

~~~sh
python3 scripts/test_link72.py --build "$(cat output/hack-build-path.txt)" --trade-save ../../output/route480.sav --captures ../../output/link72
~~~

| Quadro | Resultado observado |
|---|---|
| 100 | Entrada direta em CB2_StartCreateTradeMenu com duas equipes em RAM e conexão por cabo já ativa |
| 440 | Cada jogador vê a equipe do outro. Wartortle no primeiro slot de A e Butterfree no de B |
| 3800 | Depois de escolher a opção Trocar, confirmar, assistir à animação e passar pelo salvamento, Butterfree está com A e Wartortle com B |
| 3980 | A opção Voltar encerrou a sessão. Ambos têm estado de link zero, sem parceiro e com o callback CB2_ReturnToFieldLink |

O teste confere os identificadores de personalidade e treinador original nos dois primeiros registros de cada equipe gravada na memória flash de 128 KiB. Os dois arquivos de teste são temporários. As imagens opcionais de antes e depois permanecem na pasta indicada. A leitura da flash não constitui carregamento de campanha após reinício.

## O que exige outro ambiente

- **Cabo no GBA.** Para conferir também o caminho completo, iniciar dois saves descartáveis com personagens distintos e dois Pokémon elegíveis por equipe. Entrar no Clube de Comunicação pelo mapa, comparar as ofertas em PT-BR e EN, confirmar, sair, salvar e reabrir ambos os jogos. Conferir espécie, treinador original e equipe antes e depois. Repetir com cancelamento antes da confirmação e desconexão durante o lobby.
- **Jogos sem fio.** O cabo em SIO_MULTI não oferece a rede RFU dos minijogos. O teste de retorno sem parceiro da etapa 109 continua útil. Pokémon Jump, Dodrio Berry Picking e Berry Crush exigem duas estações compatíveis com RFU para validar a partida, resultados, cancelamento e retorno.
- **PC nativo.** O código em games/super-fire-red/native/port.patch retorna falso em IsWirelessAdapterConnected no alvo PORTABLE e impede iniciar a tarefa da Union Room. Não há sessão sem fio disponível nessa implementação. Rodar dois executáveis independentes não estabelece comunicação.

A [issue 72](https://github.com/matheus013/pokemon-g-world/issues/72) mantém esses critérios separados do teste de cabo e da troca isolada.
