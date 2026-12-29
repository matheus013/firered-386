# Compilação para GBA e PC

Execute na raiz do repositório:

```sh
make -C games/super-fire-red -f hack.mk gba
make -C games/super-fire-red -f hack.mk pc
```

`make -C games/super-fire-red -f hack.mk` sem argumento equivale a `make -C games/super-fire-red -f hack.mk gba`; `make -C games/super-fire-red -f hack.mk native` equivale a `make -C games/super-fire-red -f hack.mk pc`. A ROM fica em `games/super-fire-red/output/pokemon-g-world-dev.gba`. O executável fica em `games/super-fire-red/output/pc/windows/pokemon-g-world.exe` ou `games/super-fire-red/output/pc/linux/pokemon-g-world`.

A versão PC é um **port nativo experimental**: compila os fontes C da engine para x86 de 32 bits e usa SDL2 para janela, entrada e áudio, com renderização da plataforma em C. Não inclui um interpretador de CPU ARM nem exige abrir uma ROM em tempo de execução. O build GBA é usado como etapa intermediária para gerar os mesmos recursos gráficos, de áudio e scripts.

## Ambiente e comandos

A compilação usa Ubuntu, diretamente ou através do WSL. No Windows deste projeto:

```powershell
wsl -d Ubuntu -u root -- make -C games/super-fire-red -f hack.mk setup-native
wsl -d Ubuntu -u root -- make -C games/super-fire-red -f hack.mk gba
wsl -d Ubuntu -u root -- make -C games/super-fire-red -f hack.mk pc
```

O ambiente GBA precisa das dependências descritas no [README](../README.md). `setup-native` instala GCC multilib, SDL2 de 32 bits e MinGW i686, e baixa o SDK oficial SDL2 2.30.11 com SHA-256 verificado. Em Ubuntu sem privilégios de root, execute `sudo bash games/super-fire-red/scripts/setup_native.sh`.

```sh
make -C games/super-fire-red -f hack.mk pc PC_PLATFORM=windows
make -C games/super-fire-red -f hack.mk pc PC_PLATFORM=linux
make -C games/super-fire-red -f hack.mk baseline
make -C games/super-fire-red -f hack.mk setup
```

O padrão de PC é Windows quando `OS=Windows_NT` ou `WSL_DISTRO_NAME` está definido; fora desses ambientes, é Linux. Com GNU Make instalado no Windows, os alvos chamam wrappers PowerShell que usam o WSL Ubuntu. Ponteiros de 32 bits são necessários para os formatos de dados e scripts existentes.

A compilação trabalha no cache Linux `~/.cache/firered-386`, preservando `games/super-fire-red/`. `games/super-fire-red/native/port.patch` é aplicado somente à cópia usada no alvo PC. IA, regras e equipes continuam compartilhadas com a hack; GBA mantém seu código de plataforma original.

## Execução e controles

No Windows, mantenha `SDL2.dll` ao lado do executável. No Linux, instale o runtime SDL2 i386; o binário depende da versão de libc/SDL2 do ambiente de compilação e não é um pacote universal para qualquer distribuição.

| Função | Tecla |
| --- | --- |
| Direcional | Setas |
| A / B | Z / X |
| Start | Enter |
| Select | Barra invertida |
| L / R | A / S |
| Velocidade 1× a 9× | 1 a 9 na fileira superior |
| Velocidade 10× | 0 na fileira superior |
| Aceleração temporária até 10× | Segurar Espaço ou RT no Windows |
| Ajuda dos controles | F1 |
| Alternar filtro 1×, 2× ou 4× | F6 |

Em **Opções → Velocidade**, use esquerda ou direita e saia do menu para aplicar. A janela mostra o multiplicador ativo. Ao soltar Espaço ou RT, a velocidade volta à seleção anterior. Cada sessão começa em 1×. A taxa efetiva depende da máquina e da cena. O controle de velocidade existe apenas no PC.

O controle Xbox 360 foi reconhecido via XInput no Windows. A validação de outros modelos, de todos os fluxos e da qualidade do áudio em velocidades altas permanece parcial.

O nome dos executáveis mudou para `pokemon-g-world`. O identificador interno foi preservado para manter os caminhos de dados. Saves e configurações ficam no diretório retornado por SDL_GetPrefPath, sob `matheus013/firered-386`, separados dos saves de emuladores. `FIRERED_PC_SAVE_DIR` permite escolher um diretório existente. O compilador verifica tamanhos e offsets essenciais do save. A memória adicional usada pelo deslocamento dos blocos de save é reservada explicitamente no host.

Para importar um save, use uma cópia chamada `firered-386.sav`; a compatibilidade completa entre versões e plataformas ainda não foi validada.

## Testes e limites

```powershell
python games/super-fire-red/scripts/test_native.py --platform windows
```

```sh
python3 games/super-fire-red/scripts/test_native.py --platform linux
```

O script usa drivers SDL de teste, pastas de save isoladas e entrada por quadro. Verifica abertura, escolha Normal/Hardcore e randomizer; gera logs, imagens BMP e `results.json` em `games/super-fire-red/output/native-tests/<plataforma>`. `--save CAMINHO` acrescenta a abertura de uma cópia de um save existente. Esses testes não equivalem a zerar o jogo nem validam áudio, batalhas completas, todos os mapas ou periféricos.

Validação local de 23/10/2026: **12 casos passaram**, seis no Windows e seis no Linux: abertura, Normal, Hardcore, randomizer, importação de save e gravação/recarga pelo menu do jogo. No último caso, o contador de save avançou de 31 para 32 e permaneceu em 32 na recarga. A fixture veio de um teste assistido de GBA e já estava no ginásio de Pewter; não representa progressão da campanha no port. [Hashes, estados e escopo dos testes](../games/super-fire-red/hack-data/native_validation.json).

O comando completo `make -C games/super-fire-red -f hack.mk pc` passou. A ROM gerada por `make -C games/super-fire-red -f hack.mk gba` manteve SHA-256 `0b8e7bda6ee3a63846317f525a4b09e3accd8b87cf0d46db0502d4898fe6f63f`. O alvo PC não mudou os fontes da versão GBA.

Os hooks opcionais `FIRERED_PC_TEST_FRAMES`, `FIRERED_PC_TEST_FAST`, `FIRERED_PC_TEST_INPUT` e `FIRERED_PC_SCREENSHOT` servem aos testes. Cada linha de entrada contém quadro inicial, quadro final exclusivo e máscara hexadecimal dos botões GBA.

Link cable, RFU, multiboot e conectividade com GameCube não estão implementados na versão PC. A inclusão dos programas multiboot nos dados não implementa os periféricos. O port não substitui o VBA Link para partidas em rede. A campanha completa e o pós-jogo também não foram validados no port.

## Origem

A camada de plataforma deriva de [pokefirered-dualscreen](https://github.com/venom13/pokefirered-dualscreen/tree/cd551d2c6ae5536a2599114fed5ed823a9c9678c), revisão `cd551d2c6ae5536a2599114fed5ed823a9c9678c`, adaptada para desktop com janela única. A IA desta hack foi preservada. Licença e atribuições estão em `games/super-fire-red/native/licenses/`; a licença SDL2 acompanha o build Windows.

## Tela cheia em monitor Full HD

Com o jogo fechado e a área de trabalho em 1920 × 1080, execute na raiz
`python games/super-fire-red/scripts/desktop_fullhd.py`. Para recuperar o
perfil anterior, repita com `--restore`. A restauração recupera o arquivo
inteiro salvo na primeira aplicação, inclusive volume e demais opções.

O perfil usa tela cheia na resolução da área de trabalho, escala inteira
e proporção clássica. Em 1080p, 240 × 160 vira 1440 × 960 em 6× com margens.
O perfil não muda o monitor, a ROM, os sprites nem o arquivo de progresso.
O teste automático verificou o arquivo de configuração em pasta temporária.
A apresentação do port experimental no Windows ainda requer validação visual.

## Suavização opcional do port 2D

Para ativar na sessão atual do PowerShell, execute antes de abrir o port
compilado com o filtro.

```powershell
$env:FIRERED_HD = '1'
& '.\games\super-fire-red\output\pc\windows\firered-386.exe'
```

No Linux, use `FIRERED_HD=1 games/super-fire-red/output/pc/linux/pokemon-g-world`.
Com a variável ausente ou em 0, o port usa a apresentação clássica.

O filtro trata a imagem após a composição dos sprites, fundos e textos. A CPU
gera quatro amostras por pixel, mantendo as linhas retas e misturando a cor
das diagonais com a do centro. O SDL2 usa interpolação linear na escala final.
O uso da GPU depende do backend SDL ativo. Na resolução clássica a textura
intermediária é 480 × 320. A saída segue a janela ou o monitor. A arte original
permanece intacta. A suavização também pode deixar letras pequenas menos nítidas.

Para testar a implementação sem abrir a campanha, na pasta games/super-fire-red
execute `cc scripts/test_pixel_hd.c -o /tmp/test_hd && /tmp/test_hd`.
Para comparar uma captura de 240 × 160 nas duas escalas, compile
`cc -I native/runtime/src/platform scripts/preview_desktop_hd.c -lSDL2 -lpng -o /tmp/preview_hd`
e execute `/tmp/preview_hd entrada.png original.png suave.png`.

## v0.6.0 · etapa 83

Windows e Linux passaram nos testes de abertura, Normal, Hardcore, Randomizer, importação e gravação com releitura. O [diário](MULTIREGION_WORKLOG.md) registra o SHA-256 do GBA usado nos dois builds. A campanha nativa completa ainda precisa de validação.

## Etapa 81 — Sincronização com a expansão

A compilação de PC grava build.json ao lado do executável. O arquivo registra plataforma, SHA-256 da ROM de origem, SHA-256 do executável e contagem das unidades compiladas. Na raiz, use o mesmo PC_PLATFORM nos dois comandos.

```sh
make -C games/super-fire-red -f hack.mk pc PC_PLATFORM=windows
make -C games/super-fire-red -f hack.mk check-pc PC_PLATFORM=windows
```

Execute a verificação do Windows no próprio Windows. Para Linux, use PC_PLATFORM=linux em Linux. O alvo check-pc compara os arquivos existentes antes de executar os testes. Para importar um save em diretório temporário, use também a opção --save do test_native.py com --check-gba e o caminho da ROM. Os hashes verificam a correspondência dos artefatos, sem avaliar se o checkout mudou depois da compilação.

Na etapa 81, o build foi executado no contêiner Debian com SDL2 e MinGW, usando a árvore de produção gerada para GBA. Windows e Linux compilaram 309 unidades C e 361 de dados. A ROM de referência tem SHA-256 0033caf9e4e209d4c8bc66c5495158aa648f12f365472ea0dbdd26d016a171f4. As duas plataformas passaram nos testes de abertura, Normal, Hardcore, randomizer, importação e nova gravação com reinício. A cópia do save da campanha após Brock voltou ao ginásio com seis integrantes e contador de gravação de 8 para 9. O teste dispensa diálogos de retomada antes de abrir o menu. Uma entrada incompatível foi rejeitada.

O executável Windows contém os símbolos dos três boletins. Os testes de roteiro dos boletins ocorreram no mGBA. Áudio, controles físicos e campanha integral em PC permanecem sem validação. Os registros de outubro acima são históricos.
