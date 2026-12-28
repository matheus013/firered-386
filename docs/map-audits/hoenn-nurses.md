# Cura nos Centros Pokémon do leste de Hoenn

O mGBA executou quatro sessões independentes. Cada sessão começou na porta
do Centro com um Blastoise a 1 HP e Surf a 0 PP. A partir daí o teste usou
o direcional para entrar e chegar ao balcão, confirmou o atendimento com A,
fechou o diálogo e saiu a pé. Os quatro casos passaram com HP completo,
15 PP de Surf e o ponto de retorno gravado em lastHealLocation.

| Cidade | Coordenadas externas após a saída |
|---|---|
| Mossdeep | 28, 17 |
| Sootopolis | 43, 32 |
| Pacifidlog | 8, 16 |
| Ever Grande | 27, 49 |

Para repetir, use uma cópia descartável compilada com o toolchain GBA,
libmgba e libpng disponíveis. O teste instrumenta main.c e overworld.c
da cópia. A variável DEWFORD_ACTIVE deve estar desativada.

~~~sh
python3 -B games/super-fire-red/scripts/test_hoenn_nurses.py /tmp/nurse26
~~~

As capturas e o log ficam em nurses dentro da cópia. O teste verifica o
destino de cura em memória. Não simula derrota, reabertura do save, uso de
Fly ou o limite de três curas do Hardcore.
