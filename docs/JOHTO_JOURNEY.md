# Johto a pé de New Bark a Violet e de volta

O mGBA completou a viagem em uma única sessão. Foram 692 comandos de
deslocamento, 346 em cada sentido, e 17 capturas de 240×160. A posição
inicial foi preparada em New Bark, na frente da casa do jogador em (20, 12).
Depois da partida, o teste enviou somente direções. O portão da Route 31
foi atravessado pelas entradas normais do mapa.

| Comando | Local | Captura local |
| ---: | --- | --- |
| 0 | New Bark | johto-case1-step0.png |
| 21 | Route 29 | johto-case1-step1.png |
| 119 | Cherrygrove | johto-case1-step2.png |
| 139 | Frente do Centro de Cherrygrove | johto-case1-step3.png |
| 160 | Route 30 | johto-case1-step4.png |
| 247 | Route 31 | johto-case1-step5.png |
| 325 | Portão de Violet | johto-case1-step6.png |
| 336 | Violet | johto-case1-step7.png |
| 346 | Frente do Centro de Violet | johto-case1-step8.png |
| 357 | Portão no retorno | johto-case1-step9.png |
| 553 | Frente do Centro de Cherrygrove | johto-case1-step13.png |
| 692 | Casa em New Bark | johto-case1-step16.png |

O roteiro evita a área de deslocamento de NPCs que caminham. O teste
verifica mapa, posição e ausência de Surf a cada comando. O registro final
começa com `b5022c00140c0000`, indicando 693 posições com a inicial,
grupo 44, mapa 0, coordenadas (20, 12), a pé e sem erro.

## Reprodução

Na raiz do repositório, use Linux com o ambiente de compilação GBA,
agbcc em `~/.cache/firered-386/agbcc`, libmgba e libpng.

```sh
python3 scripts/test_johto_connectivity.py
python3 scripts/test_johto_journey.py
```

A execução cria uma cópia isolada para compilar. As capturas e os arquivos
`results.json` e `emulator.log` ficam em
`games/super-fire-red/output/tests/johto-journey/`.

## Limites

Esta execução usa o cenário de teste com Blastoise nível 100, Repel,
quinta insígnia e flags de treinadores vencidos. O objetivo é verificar
a geografia e as transições. A viagem não entra nos Centros nem valida
encontros, batalhas ou a progressão da história até Johto.
