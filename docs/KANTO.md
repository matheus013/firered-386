# Kanto, conexões e lendários · etapa 102

O painel mede cobertura do conteúdo listado aqui. A partida única desde Pallet, sem teleportes, continua no backlog de balanceamento. Os testes do mGBA começam em pontos preparados.

## História

O teste [test_kanto_catalog.py](../games/super-fire-red/scripts/test_kanto_catalog.py) verifica as oito insígnias, a marca da Liga e oito mapas com marcos da campanha. Inclui o laboratório, o Silph Scope, o resgate de Fuji, a Poké Flauta, a Master Ball, o Rubi, a Safira e a rede de Celio. A leitura dos scripts não comprova a ordem ou a acessibilidade de cada cena.

Brock explica a reutilização das TMs. Lavender acompanha o resgate de Fuji. Oak explica a sincronização das pesquisas no retorno. Em Sevii, as pistas indicam Daisy e a limonada de Celadon. Celio instala o Rubi uma vez. Recusar o próximo pedido mantém o Tri-Pass até o jogador aceitar.

Em inglês e PT-BR, `test_kanto_handoff.py` passou em dez situações por idioma. Quatro verificam itens e estado de Celio, quatro exercitam os assistentes de Oak e duas comparam Lavender antes e depois do resgate.

## Conexões

Os assistentes de Oak oferecem orientações opcionais. O mGBA passou nas quatro suítes abaixo.

| Grupo | Percurso ou condição | Teste |
|---|---|---|
| Porto de Vermilion | New Bark e Littleroot após a Liga | test_region_ferry |
| Trem | Saffron e Goldenrod após visitar a cidade | test_goldenrod_station |
| Passagem de Johto | Rota 22 e Victory Road após Silver e a Liga | test_kanto_crossings |
| Balsa | Lilycove para Olivine com o sinal ativo | test_olivine_ferry |

## Eventos fixos

O catálogo encontrou 21 espécies em 23 encontros. Lugia e Ho-Oh têm locais adicionais em Navel Rock. A contagem inclui míticos e exclui raids. Em Slateport, a rota do diário permite embarcar mesmo sem o Old Sea Map na mochila.

Em `test_kanto_legends.py`, quatro vitórias por nocaute deixaram a marca de captura desligada e quatro capturas a ativaram. Articuno, Zapdos, Moltres e Mewtwo usam essa marca ao recarregar o mapa. O teste usa batalhas independentes e não acompanha a saída e a reentrada no mesmo save. As regras de captura Hardcore continuam valendo.

Também passaram os testes pontuais de Johto, Celebi, Hoenn, Regis, Sky Pillar, Latios, Latias, Jirachi, Mew, Aurora Ticket e triângulo de Birth Island. O catálogo não certifica todos os desfechos em cada local.

## Plataformas

GBA compilado. Windows e Linux passaram nos seis testes nativos por plataforma, incluindo importação e gravação de save. Os cenários específicos de mapas foram exercitados no mGBA.
