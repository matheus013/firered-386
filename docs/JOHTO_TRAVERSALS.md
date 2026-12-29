# Travessias e serviços de Johto · etapa 98

A expansão usa os tilesets locais. O [catálogo do GitHub](GEOGRAPHY_GITHUB.md) orientou a identificação das áreas. Os scripts abaixo ficam em `games/super-fire-red/scripts` e recebem como primeiro argumento uma cópia descartável da compilação GBA. Cada cenário do mGBA começa em uma posição preparada.

| Script | Resultado |
|---|---|
| `test_national_park.py` | Travessia da Rota 35 à Rota 36 e volta pelo parque, incluindo as duas alas do portão e as duas soleiras ao sul. |
| `test_park_contest.py` | 3 capturas. Butterfree nível 25, Pinsir nível 30 e Scyther nível 35. O teste instrumenta a escolha da Master Ball. Confere o Pokémon recebido, as três Net Balls de prêmio e o marcador de participação. |
| `test_goldenrod_store.py --ptbr` | 16 cenários. Compra do primeiro item em seis andares no Normal e no Hardcore. Quatro viagens no elevador. As escadas do 5F levam ao 6F. |
| `test_silver.py` | 502 comandos da Rota 28 ao cume e de volta, passando pela encosta entre 2F e 3F e pela neve antes do topo. 17 capturas de tela. |
| `test_silver_shore.py` | 3 cenários. Acesso pela Rota 43 antes e depois do marcador de captura do Gyarados vermelho, caminhada sobre a margem exposta e retorno. No cume, o acampamento alternou o marcador de noite e manhã. |
| `probe_regional_doors.py` | 16 cenários, incluindo ida e volta pelas portas de Ecruteak (57,25) e Olivine (31,15). |
| `test_region_coaches.py` | 28 acessos ao editor, cancelamento e movimento subsequente. O último ocorre no lobby de Ecruteak. |

O concurso é opcional, com uma tentativa por visita. As bolas são do jogador. A maré baixa depende do evento do Gyarados e a iluminação do cume depende da escolha do jogador. O relógio da base não informa a hora local. O lobby tem avaliação de amizade e esforço e acesso ao editor nas regras do modo escolhido. Os testes não cobrem a campanha completa, os créditos, todas as compras, o balanceamento, a recarga no meio do concurso nem as versões nativas.

## Percursos complementares

O teste test_olivine_port.py confirmou 20 viagens de ida e volta no mGBA, com 18 cabines em três andares, porta da cidade e percurso entre o portão, o píer e o corredor. Cada caso começou em posição preparada. O teste test_kanto_crossings.py passou em oito cenários com acesso, cancelamento e bloqueio dos guias da Rota 22 e de Victory Road. A passagem exige vencer a Liga de Kanto e Silver.
