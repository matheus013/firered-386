# Hoenn · Auditoria da história principal

A etapa 99 acrescenta [investigações e transmissão final](REGIONAL_EVENTS.md) ao roteiro descrito abaixo. A transmissão exige Johto em 4, Hoenn em 19 e os relatórios em 4 ou 5.

Etapa 97. O roteiro próprio do G World tem 19 avanços numerados em `VAR_HOENN_STORY`. O grafo estático encontrou os 19 a partir de eventos vinculados aos mapas. Isso mede a cobertura das transições declaradas. Ainda falta validar a campanha inteira em um único save desde Pallet, reservada para a etapa de balanceamento.

## Roteiro auditado

| Estado | Objetivo | Evidência local |
|---|---|---|
| 0 → 1 → 2 → 3 | Na Rota 101, atender Birch, escolher um inicial e vencer ou capturar Zigzagoon | Gatilho de coordenada e bolsa. A tentativa após fuga reutiliza o inicial recebido. |
| 3 → 4 → 5 | Vencer May em casa e visitar a recepção da Devon | Vermilion até a Devon em 496 comandos, com 6 batalhas de treinadores e 12 selvagens. |
| 5 → 6 → 7 | Consultar o engenheiro e identificar o sinal correto no estaleiro de Slateport | 9 casos do primeiro sinal, incluindo ordem, sinal errado e recarga da gravação após o prêmio. |
| 7 → 8 → 9 | Derrotar os infiltrados Aqua e Magma na ordem | Duas lutas em dupla. O montanhista não inicia antes do marinheiro. |
| 9 → 10 → 11 | Consultar o pesquisador do Monte Chimney e operar a válvula da sala 9 na Seafloor Cavern | 8 casos, incluindo válvula errada, recarga e prêmio único. |
| 11 → 12 → 13 | Conferir o registro Magma e o caixote Aqua nos primeiros andares | 7 casos, incluindo emblema já na mochila, ordem incorreta e recarga. |
| 13 → 14 → 15 | Verificar a válvula no 4F Magma e a doca no B2F Aqua | 7 casos, incluindo recarga em B2F. |
| 15 → 16 → 17 | Resolver Groudon e Kyogre, depois Rayquaza. Confirmar o alerta em Mossdeep e o resgate em Slateport | 8 casos de comunicação, incluindo ausência da condição de Rayquaza, sinal incorreto e recarga. |
| 17 → 18 | Registrar a Liga de Hoenn em Ever Grande | Exige oito derrotas de líderes, quatro da Elite e Wallace. O registro só ocorre mediante confirmação. |
| 18 → 19 | Concluir a transmissão em Goldenrod 5F | Requer também o progresso de Johto e seus oito líderes. O estado 19 abre a retomada dos relatórios regionais. |

Os encontros obrigatórios foram exercitados separadamente. Passaram 12 casos de Groudon e Kyogre e 19 de Rayquaza, Latios e Latias, incluindo pré-requisitos, captura, fuga e nocaute nos modos Normal e Hardcore. A seleção das ações é automatizada. As duas últimas espécies são opcionais.

## Ginásios de Hoenn

Os oito ginásios tinham geografia, mas faltavam confrontos. Cada líder agora habilita a vitória regional pelo identificador do treinador. Tate e Liza compartilham a mesma vitória. Juan ocupa o antigo slot reservado 38 e Wallace mantém o identificador 86 na Liga. Os oito times provisórios usam seis integrantes e golpes por nível. O balanceamento continua no backlog. Os personagens em campo usam representações disponíveis do G World.

| Ginásio | Liderança | ID | Nível provisório |
|---|---|---:|---:|
| Rustboro | Roxanne | 27 | 85 |
| Dewford | Brawly | 28 | 86 |
| Mauville | Wattson | 82 | 87 |
| Lavaridge | Flannery | 83 | 88 |
| Petalburg | Norman | 84 | 89 |
| Fortree | Winona | 85 | 90 |
| Mossdeep | Tate e Liza | 29 | 91 |
| Sootopolis | Juan | 38 | 92 |

O mGBA confirmou oito vitórias em dupla, uma por ginásio, com os respectivos identificadores e flags. As provas de acesso aos mapas também passaram nos 15 casos locais, divididos em 3 iniciais, 3 ocidentais e 9 orientais. O teste de batalha começa imediatamente diante do líder, enquanto os testes de geografia usam trajetos próprios.

## Reproduzir

Os comandos partem de `games/super-fire-red`. Para os testes mGBA use uma cópia compilada descartável da etapa, com o caminho em `BUILD`. Eles instrumentam a cópia. Não use o diretório de desenvolvimento nem um save pessoal. As provas de combate elevam artificialmente os atributos da dupla do jogador. O teste de chegada prepara a Liga de Kanto como concluída e percorre o trecho a partir de Vermilion.

```sh
python3 -B scripts/test_hoenn_story_chain.py
python3 -B scripts/test_hoenn_arrival.py "$BUILD"
python3 -B scripts/test_hoenn_beacon.py "$BUILD" --ptbr
python3 -B scripts/test_hoenn_scouts.py "$BUILD" --ptbr
python3 -B scripts/test_chimney_valves.py "$BUILD" --ptbr
python3 -B scripts/test_hideout_logs.py "$BUILD" --ptbr
python3 -B scripts/test_hideout_logs.py "$BUILD" --ptbr --depths
python3 -B scripts/test_hoenn_legends.py "$BUILD" --ptbr
python3 -B scripts/test_hoenn_legends.py "$BUILD" --ptbr --sky
python3 -B scripts/test_sky_relay.py "$BUILD" --ptbr
python3 -B scripts/test_hoenn_gym_battles.py "$BUILD"
python3 -B scripts/test_early_gyms.py "$BUILD"
python3 -B scripts/test_western_gyms.py "$BUILD"
python3 -B scripts/test_eastern_gyms.py "$BUILD"
```

O teste de transições interpreta os desvios locais e compara os estados numéricos. Permite os dois resultados de combates e escolhas, sem verificar automaticamente se cada condição externa pode ser obtida. Os testes de recarga partem de estados preparados e não comprovam a persistência de todas as escolhas de uma partida contínua. A etapa alterou o teste de registro Magma para aguardar o fechamento dos diálogos extras do emblema e verificar que a mochila não recebe uma segunda unidade.

Referências de estrutura de mapas consultadas no [Route101](https://github.com/pret/pokeemerald/blob/master/data/maps/Route101/scripts.inc) e no [Hall of Fame](https://github.com/pret/pokeemerald/blob/master/data/maps/EverGrandeCity_HallOfFame/scripts.inc) do projeto pret/pokeemerald.
