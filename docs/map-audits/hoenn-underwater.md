# Fundo do mar e passagem para Sootopolis

O teste estático usa os blocos instalados no FireRed e os atributos carregados pelos
cabeçalhos dos tilesets. A altitude zero é compatível com a altitude do piso nas
duas células da Rota 127 em (72, 10) e (72, 11).

| Rota | Células de mergulho com retorno na mesma posição |
|---|---:|
| 124 | 188 |
| 126 | 1.349 |
| 127 | 1.036 |
| 128 | 491 |
| **Total** | **3.064** |

A passagem para Sootopolis sai da Rota 126 submersa em (45, 65) e chega à
câmara em (9, 8). As posições de chegada entre a câmara e a cidade são (9, 6)
e (29, 53). As duas áreas têm dimensões diferentes. A saída para o sul usa a
única seta ativa em (9, 8). O piso é caminhável e as células com teto usam
MB_UNDERWATER_BLOCKED_ABOVE.

A conversão usou os mapas locais de Emerald, com o tileset General já instalado
e o secundário underwater compactado por scripts/convert_hoenn_tilesets.py.
Três cópias de metatiles com bloqueio de subida (índices locais 236–238)
protegem 31 posições na Rota 127 e uma na 128. Os pixels foram preservados.
Os relatórios hoenn-underwater_*-pixels.json cobrem 24.200 células e
6.195.200 pixels estáticos nos cinco mapas.

Só há uma divisa submersa transitável, entre 127 e 128, com oito células.
As bordas 124–126 e 126–127 são fechadas. A Marine Cave, a Seafloor Cavern,
a fauna, os itens e as animações próprias das algas permanecem pendentes.

```sh
python -B -m unittest scripts.test_hoenn_underwater scripts.test_hoenn_connectivity scripts.test_region_metatiles
```

## Ida e volta no mGBA

Com Surf em água profunda ligada ao fundo, pressione A para mergulhar e B
para emergir onde não houver teto. Nesta etapa não há exigência de outra
insígnia ou de um golpe equipado para mergulhar.

O teste games/super-fire-red/scripts/test_sootopolis_dive.py recebe o caminho
de uma cópia descartável já compilada. A instrumentação prepara o jogador na
Rota 126 em (45, 66), com Surf e Repel. A partir daí usa somente os botões
do jogo. Foram verificados 11 pontos na mesma sessão, incluindo entrada na
câmara, subida em Sootopolis, novo mergulho e retorno à posição inicial.
A saída da caverna inclui um passo automático. O personagem ainda utiliza
o sprite terrestre no fundo do mar.

O teste não cobre a obtenção de Surf, o acesso pela campanha, os encontros
ou as outras três rotas submersas no emulador.
