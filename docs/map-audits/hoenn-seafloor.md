# Seafloor Cavern

A Rota 128 tem uma passagem no fundo do mar em (38, 26). A câmara
submersa e o salão da entrada usam escalas diferentes. A subida leva
a (10, 17) e o mergulho de volta leva a (6, 5). A partir da entrada,
nove salas usam a geometria de Emerald. As saídas especiais nas salas
4 e 6 levam à porta do salão inicial. As salas 6 e 7 usam um conjunto
próprio de blocos com as correntes.

A [auditoria estática](hoenn-seafloor-pixels.json) verificou 4.699
células e 1.202.944 pixels nos 11 mapas, incluindo colisões e elevações.

## Testes

```sh
python -B -m unittest scripts.test_hoenn_underwater scripts.test_hoenn_connectivity scripts.test_region_metatiles
python3 -B games/super-fire-red/scripts/test_sootopolis_dive.py /tmp/sea-floor --seafloor
```

O segundo comando exige uma cópia descartável do projeto já compilada,
libmgba e libpng. O teste no mGBA inicia com Surf e Repel preparados em
(38, 27) na Rota 128. O jogador mergulha, entra na câmara, emerge no
salão, desembarca, entra na primeira sala e retorna à posição inicial,
usando apenas os controles do jogo após a preparação. Foram registrados
42 comandos e 15 capturas em uma sessão. O mesmo teste sem a opção
`--seafloor` verificou a passagem de Sootopolis.

## Travessia integral

```sh
python3 -B games/super-fire-red/scripts/test_sootopolis_dive.py /tmp/sea-floor --all-rooms
```

O teste integral passou no mGBA com 396 comandos e 39 capturas em uma
sessão. A partir do mesmo ponto preparado na Rota 128, percorreu as salas
1 → 5 → 4 → 5 → 4 → 2 → 6 → 3 → 8 → 9, chegou à margem interna em
(13, 41) e voltou pelas salas 8 → 3 → 7 → 2 → 1. As correntes das salas
6 e 7 deslocaram o jogador automaticamente. O teste verificou posição,
mapa e estado de Surf em cada etapa e terminou em (38, 27) na Rota 128.

Faltam os quebra-cabeças de pedras, personagens, encontros, itens e eventos
da campanha. O percurso com encontros ativos não foi avaliado.
