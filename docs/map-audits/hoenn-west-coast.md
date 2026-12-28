# Costa oeste de Hoenn no mGBA

O teste completou 422 comandos em uma sessão do mGBA. Partiu da Rota 104,
atravessou as Rotas 105 e 106 com Surf, entrou e saiu do Centro Pokémon de
Dewford e voltou à posição inicial. O jogo recebeu os comandos pelo controle.
O único reposicionamento do teste ocorreu na preparação do novo jogo.

| Comando | Local | Coordenadas | Estado |
| ---: | --- | --- | --- |
| 0 | Rota 104 | 39, 62 | A pé |
| 32 | Rota 104 | 20, 75 | Início de Surf |
| 37 | Rota 105 | 20, 0 | Surf |
| 119 | Rota 106 | 20, 0 | Surf |
| 190 | Dewford | 11, 0 | Surf |
| 199 | Dewford | 11, 9 | Desembarque |
| 211 | Centro Pokémon de Dewford | 7, 8 | Entrada |
| 212 | Dewford | 2, 11 | Saída |
| 224 | Dewford | 11, 8 | Início de Surf |
| 233 | Rota 106 | 71, 19 | Surf |
| 304 | Rota 105 | 20, 79 | Surf |
| 386 | Rota 104 | 20, 79 | Surf |
| 391 | Rota 104 | 20, 74 | Desembarque |
| 422 | Rota 104 | 39, 62 | A pé |

O registro final começa com `case=1 stage=3 text=a7012b0f273e0000`. Os
14 PNGs de 240 × 160 passaram pela verificação de integridade. Os quatro
grupos de gráficos aquáticos monitorados (432, 464, 496 e 480) mudaram
durante a observação na Rota 105.

## Como repetir

Use uma cópia descartável da compilação de `test_dewford_journey.py` gerada
na mesma revisão, com as dependências de GBA e mGBA instaladas no Linux.
O script recompila os arquivos de instrumentação nessa cópia.

```bash
unset DEWFORD_ACTIVE
python3 -B scripts/test_hoenn_west_coast.py
build=$(mktemp -d)
cp -a "$(cat games/super-fire-red/output/tests/dewford-journey/build-path.txt)/." "$build/"
python3 -B scripts/run_hoenn_west_coast.py "$build"
```

O relatório `results.json`, os logs e os arquivos `coast-case1-step0.png`
a `coast-case1-step13.png` ficam em `$build/west-results/`. A cópia local
desta execução está em `games/super-fire-red/output/tests/hoenn-west-coast/`.

## Limites da execução

A primeira compilação era anterior à integração do Pokémon seguidor. Os arquivos
`map.json` e `map.bin` dos quatro mapas externos coincidiram com os arquivos
da expansão. A preparação concedeu a quinta insígnia, Blastoise no nível 100
com Surf e Repel, e marcou os treinadores como derrotados. A execução cobre
geografia, transições e portas. Progressão da campanha, combates, cura,
persistência e o comportamento do seguidor exigem testes separados.

## Costa sul em uma sessão

O segundo teste repetiu os 422 comandos com o acompanhante atualizado.
A opção `--slateport` prolonga a mesma viagem após a saída do Centro de
Dewford. No mGBA foram 928 comandos em uma sessão e 28 capturas verificadas,
sem reposicionar o jogador após a preparação inicial.

| Comando | Local | Captura |
| ---: | --- | ---: |
| 212 | Saída do Centro de Dewford | 7 |
| 465 | Entrada no Centro de Slateport | 14 |
| 466 | Saída em Slateport | 15 |
| 700 | Desembarque em Dewford | 21 |
| 928 | Retorno à Rota 104 em (39, 62) | 27 |

```sh
python3 scripts/run_hoenn_west_coast.py "$build" --slateport
```

Use uma cópia de teste compilada com as fontes atuais. O relatório fica
em `$build/south-results/`. A cópia local ficou em
`games/super-fire-red/output/tests/hoenn-south/`. Esta viagem inclui
quatro ativações de Surf e a passagem pelos dois Centros. Repel e as
flags de treinadores vencidos continuam ativos. A validação com combates
cobre [o trecho oriental](../DEWFORD_SLATEPORT.md).
