# VBA Link 1.8 com SDL2

Este alvo reutiliza a CPU, áudio, leitura de ROM e código de comunicação de
`../vba-link/src`. O Makefile gera cópias adaptadas do frontend SDL e do
depurador em `build/`. O frontend SDL 1.2 original continua disponível.
Os antigos overlays YUV foram substituídos pela textura RGB do SDL2.

## Linux

No Debian 12, instale `build-essential pkg-config python3 libsdl2-dev libpng-dev
zlib1g-dev python3-pil`. Execute a partir de `emulator/modern`.

```sh
make -j4
make test
python3 test_emulator.py build/vba-modern /caminho/local/jogo.gba
VBA_RESOLUTION=1080 VBA_FILTER=smooth build/vba-modern /caminho/local/jogo.gba
```

Use `make BUILD=/tmp/vba-build` para compilar fora do repositório. Passe a
mesma variável a `make test` e ajuste o caminho do executável. O compilador
emite avisos no código histórico e usa `-fpermissive`.

Alt+F6 alterna o filtro e Alt+F8 alterna a resolução. F6 e F8 sem Alt
continuam disponíveis para estados. Os filtros aceitos são `nearest`,
`smooth` e `integer`. O console informa o backend escolhido pelo SDL2.
Se a aceleração falhar, o emulador tenta o renderizador por software.

## Escopo dos testes

`make test` verifica o módulo de vídeo em memória. O teste de integração
copia uma ROM fornecida localmente para uma pasta temporária e executa o
emulador duas vezes. Verifica imagens distintas dos dois filtros, conteúdo
visível e barras laterais em 1920×1080. Se a ROM estiver em tela preta no
quadro 120, use `--frames` para selecionar outro quadro.

## Windows x64

No launcher, o perfil de vídeo aceita `auto`, `software` e `d3d11`.
O último exige Direct3D 11 com adaptador físico confirmado por DXGI.
A GPU faz a ampliação e a apresentação. A emulação do GBA continua na CPU.
Perfis antigos abrem em modo automático.

Com Python e Pillow, execute a partir de emulator/modern.

```powershell
python test_emulator.py .\vba-modern.exe jogo.gba --gpu --frames 300
python test_audio.py .\vba-modern.exe jogo.gba --driver wasapi
```

Em uma RTX 4070 Ti os dois filtros passaram em 1080p com VSync.
O WASAPI consumiu 434176 bytes em 106 callbacks em 300 quadros.
Os números dependem do jogo e do dispositivo. O teste mede entrega de PCM
ao callback e não verifica os alto-falantes.

## Cabo virtual para dois jogadores

Use duas pastas com cópias independentes do jogo e saves separados.
Em uma rede privada confiável, use uma linha por instância. Para outro
computador, substitua 127.0.0.1 pelo endereço do servidor.

```powershell
.\vba-modern.exe --link 0 --linknum 2 --linktime 1000 --flash-size 1 jogo.gba
.\vba-modern.exe --link 1 --linkaddr 127.0.0.1 --linktime 1000 --flash-size 1 jogo.gba
```

O servidor aguarda o cliente. Reserve a porta TCP 6478. Para testar com
Pillow e binutils ARM instalados, use
`python windows/test_link.py .\vba-modern.exe`.
O teste monta uma ROM de diagnóstico e verifica 16 pares de palavras
seriais em duas instâncias locais. Trocas no jogo, rede entre PCs,
RFU e sessões com três ou quatro jogadores ainda precisam de validação.
