# Johto — rotas 28, 47 e 48

Os seis mapas usam os layouts da cópia local de HNS_modern. O instalador
mantém os índices existentes de Cianwood e Route 26 North. Os portões
Reception Gate e Cliff Edge Gate ligam as áreas anteriores às novas rotas.
Cliff Edge Cave conecta três saídas por duas escadas internas. O mapa da
Route 47 tem 120×61 células e ocupa 10.125 das 10.240 células do buffer
virtual de FireRed com as margens.

## Percursos verificados em mGBA

| Percurso | Comandos | Capturas | Registro final |
| --- | ---: | ---: | --- |
| Route 26 North → Reception Gate → Route 28 e volta | 54 | 5 | `37002c490c060000` |
| Cianwood → Cliff Edge Gate → Route 47 → Cliff Edge Cave → Route 47 → Route 48 e volta | 484 | 14 | `e5012c3e0e240000` |

Cada teste usa uma nova sessão com a posição inicial preparada. O restante
usa direções do controle e transições normais. O teste compara mapa,
coordenadas e estado a pé após cada comando. O primeiro começa em (12, 6)
na Route 26 North e volta à mesma porta. O segundo começa em (14, 36)
em Cianwood, cruza as pontes, chega à célula (22, 0) da Route 48 no
comando 242 e volta à entrada original no comando 484.

A equipe de teste tem Blastoise nível 100, Repel e treinadores marcados
como vencidos. A validação cobre terreno e acessos. As novas rotas ainda
não têm NPCs, encontros ou eventos de história próprios. A ligação com
Mt. Silver, a casa da Route 28, a Safari Zone, Embedded Tower, Route 22 e
Victory Road fica fora desta etapa. A saída baixa da caverna foi verificada
na malha e na tabela de destinos, sem percurso no emulador.

## Reprodução

Na raiz do projeto, use uma cópia descartável do diretório de compilação
GBA que contenha os novos mapas, o arquivo ELF e as ferramentas do projeto.
Os testes recompilam os arquivos instrumentados da cópia e escrevem os
resultados em `johto-reception/` e `johto-cliff/` dentro dela.

```sh
python3 scripts/test_johto_routes.py
python3 scripts/run_johto_routes.py /tmp/johto-routes reception
python3 scripts/run_johto_routes.py /tmp/johto-routes cliff
```

Para regerar os mapas a partir dos arquivos locais, depois do piloto de
Johto, execute o instalador com as seções regionais 28, 47 e 48 já registradas.

```sh
python3 scripts/install_johto_routes.py --hns ../map-references/HNS_modern --game games/super-fire-red
```
