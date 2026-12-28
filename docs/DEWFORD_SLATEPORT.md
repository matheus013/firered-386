# Travessia de Dewford a Slateport e volta

O teste começa na saída do Centro de Dewford, em (2, 11). O carregador de Novo Jogo
posiciona o personagem uma vez. A partir daí, o mGBA envia comandos de direção e
confirmação. O teste compara mapa, coordenadas e estado de Surf com a posição
esperada após cada movimento. O personagem entra no Centro de Slateport, sai pela
porta e volta até a frente do Centro de Dewford na mesma sessão. O mGBA
completou os 506 comandos, com 16 capturas e sem reposicionar o personagem.

A preparação fornece Blastoise no nível 100 com Surf, a quinta insígnia, Repel e
treinadores de rota já vencidos. A execução cobre a navegação em uma viagem de
retorno. O primeiro encontro com treinadores e a obtenção dos requisitos de Surf
precisam de testes próprios.

| Passo previsto | Local | Coordenadas | Estado |
|---:|---|---|---|
| 0 | Dewford | 2, 11 | Em terra |
| 19 | Dewford | 19, 9 | Surf |
| 20 | Route 107 | 0, 9 | Surf |
| 82 | Route 108 | 0, 9 | Surf |
| 142 | Route 109 | 0, 49 | Surf |
| 184 | Route 109 | 16, 23 | Em terra |
| 212 | Slateport | 20, 59 | Em terra |
| 253 | Interior do Centro | 7, 8 | Em terra |
| 254 | Centro Pokémon de Slateport | 19, 20 | Em terra |
| 295 | Route 109 | 20, 0 | Em terra |
| 323 | Route 109 | 16, 24 | Surf |
| 365 | Route 108 | 59, 9 | Surf |
| 425 | Route 107 | 59, 9 | Surf |
| 487 | Dewford | 19, 9 | Surf |
| 488 | Dewford | 19, 10 | Em terra |
| 506 | Centro Pokémon de Dewford | 2, 11 | Em terra |

O planejador evita a área de deslocamento dos NPCs móveis. Por isso, a aproximação
à praia usa dois passos a mais que o caminho mínimo com NPCs parados.

## Como reproduzir

Na raiz do projeto, em Linux com o compilador agbcc do projeto já preparado
em `~/.cache/firered-386/agbcc`, execute os comandos abaixo. No Debian 12,
o teste usa Python 3, build-essential, binutils-arm-none-eabi, libpng-dev,
libmgba-dev, pkg-config, flex e bison. Para preparar o compilador em uma
instalação nova, execute na raiz do repositório Linux com o cache ainda vazio.

```sh
mkdir -p ~/.cache/firered-386
cp -a games/super-fire-red/tools/agbcc ~/.cache/firered-386/
(cd ~/.cache/firered-386/agbcc && bash build.sh)
```

Para executar a verificação de geometria e a viagem no mGBA, use

```sh
python3 -m unittest discover -s scripts -p 'test_region_coast.py'
python3 games/super-fire-red/scripts/test_dewford_journey.py
```

Os registros ficam em `games/super-fire-red/output/tests/dewford-journey/`.
Confira o estado final em `results.json`, o retorno do emulador em
`emulator.log` e as capturas dos pontos de passagem. A ROM instrumentada
fica em uma pasta temporária separada da versão distribuída.

As capturas locais `coast-case1-step8.png`, `coast-case1-step10.png` e
`coast-case1-step15.png` mostram a saída de Slateport, a segunda ativação de
Surf e o retorno a Dewford. A leitura do índice de comando para verificar a
animação na memória de vídeo usa 16 bits, distinguindo os passos 90 e 346.
