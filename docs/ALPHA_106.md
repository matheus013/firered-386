# Auditoria 106 · Raids, hordas e Alphas

Referência `c37b7c4c`. A conferência estática desta etapa cruzou `ChooseRaidLegend` em `src/wild_encounter.c`, a lista de `src/data/legendary_encounters.h` e o catálogo de `src/data/wild_encounters.json` do G World, incluindo os registros regionais Pilot.

- Os oito grupos são usados e têm pelo menos uma espécie. As 17 espécies distintas são lendárias. Mew, Celebi, Jirachi e Deoxys ficam fora do sorteio.
- Dos 21 mapas tratados explicitamente no seletor, 21 têm encontros terrestres com taxa positiva. Os demais usam o grupo padrão da região. Isso não verifica a acessibilidade de cada terreno.
- Em encontros terrestres elegíveis sem contrato após a Liga, um dos 512 resultados oferece raid lendária, três oferecem raid comum, oito geram horda, 16 geram Alpha solo e 484 são comuns. O contrato ativo na rota correta força o resultado 12 para Alpha ou 1 para raid comum. Safari e fantasmas sem Silph Scope seguem outra regra.

## Evidência de execução da etapa 105

Os registros locais do mGBA foram conferidos novamente. As execuções novas estão na seção seguinte.

| Teste | Cobertura |
|---|---|
| `test_alpha_generation.py` | 14 limites e 512 sorteios por configuração do randomizer. As 17 espécies apareceram nos habitats previstos. |
| `test_raid_invite.py` | Aceite e recusa da raid comum e lendária, com sorteio forçado. |
| `test_alpha_battle.py` | Seis combates preparados. Na horda, dois guardas e o líder. HP de batalha de 266, 426, 532, 639, 266 e 213 para HP normal de 213. Após as capturas todos ficaram com 213. |
| `test_alpha_traits.py` | 12 combinações de atributos, promoção shiny, preservação de natureza, forma de Unown e evolução de Wurmple. |
| `test_alpha_save.py` | Depósito, duas recargas de memória flash e evolução por pedra. |
| `test_route121_combat.py` | Seis vitórias e seis capturas em cenários independentes com espécie preparada. |

## Novas execuções no mGBA · etapa 106

Cada teste usou uma cópia descartável da compilação GBA da etapa 105. Substitua `BUILD` por uma pasta diferente para cada comando.

- `python3 scripts/test_alpha_battle.py BUILD --ptbr` passou em seis cenários. O controlador forçou uma Master Ball contra cada guarda. O código da batalha rejeitou as duas tentativas. Após derrotar os dois, foi possível capturar o líder. Os outros cinco casos não acionaram a rejeição. Os seis restauraram o HP normal de 213 após captura.
- `python3 scripts/test_route121_combat.py BUILD --flee` passou em seis cenários Hardcore. Em cada uma das rotas 121, 29 e 1, o jogador fugiu de um Alpha e de uma raid. As seis fugas preservaram o contrato sem pagar prêmio, com tipo especial e estrelas zerados no retorno ao campo.

## Limites encontrados

O teste do controlador pula a interface da mochila. Falta confirmar a mensagem e o estoque de bolas no menu, falha de captura por probabilidade, derrota e um encontro comum subsequente na mesma partida. Também falta repetir as interações no PC nativo. Os testes de inicialização e save do PC não cobrem esses combates. O conjunto atual não justifica elevar o módulo a 100%.
