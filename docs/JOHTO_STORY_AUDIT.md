# Johto · auditoria de progressão da etapa 97

A etapa 99 acrescenta [investigações e transmissão final](REGIONAL_EVENTS.md) ao roteiro descrito abaixo. A transmissão exige Johto em 4, Hoenn em 19 e os relatórios em 4 ou 5.

## Registro no Planalto Índigo

O teste test_johto_ceremony.py passou em 13 cenários no mGBA. O trajeto de (5,12) a (5,4) registrou o estado 4 a partir de 3 com Kanto e oito líderes. Faltando qualquer líder, todos ou a conclusão de Kanto, o estado continuou em 3. Os estados 2 e 4 ficaram inalterados. O teste termina antes dos créditos e do salvamento.

## Resultado

Os testes pontuais listados abaixo passaram no mGBA. Não apareceu bloqueio permanente nesses cenários. O avanço do enredo usa várias variáveis independentes. A ordem abaixo orienta a revisão e não obriga o jogador a terminar todos os arcos nessa sequência.

O principal vazio encontrado na inspeção inicial era a ausência dos líderes nos oito ginásios. Sete não tinham personagens e Goldenrod tinha só o guia. Agora há oito líderes e oito registros de vitória distintos. O PC do laboratório de Elm aponta o primeiro ginásio pendente após Silver. A transmissão conjunta exige as oito vitórias. As insígnias de Kanto mantêm suas próprias flags.

## Caminho e dependências

1. Em New Bark, aceitar o pedido de Elm, escolher um inicial e vencer Silver. `VAR_JOHTO_STORY` passa por 1, 2 e 3. A pesquisa do ovo de Mr. Pokémon segue em `VAR_0x40FE`.
2. Ativar o painel B1F em Mahogany, falar com o técnico B3F e entregar o sinal à apresentadora no 5F de Goldenrod. `VAR_0x402D` passa por 1, 2 e 3. O estúdio leste usa outro acesso pelo 3F. O vigia vem antes da administradora. É preciso ter dois Pokémon aptos.
3. O encontro do Lago da Fúria grava `VAR_0x402E = 1` na captura. O pedido do DJ, a conversa com o ancião de Dragon’s Den e a devolução da notícia usam `VAR_0x402F`. As pistas de Elm também cobrem lendários. Elas não são prova de que toda captura seja obrigatória.
4. Em Olivine, falar com o responsável no farol, visitar o herborista em Cianwood e voltar ao 3F. A cura leva `VAR_0x40F8` a 3. A sequência conjunta de rádio e farol avança em `VAR_0x40FC`. A desconexão do retransmissor de reserva usa `VAR_0x40FD`.
5. Os líderes de Violet, Azalea, Goldenrod, Ecruteak, Cianwood, Olivine, Mahogany e Blackthorn ocupam os IDs 1016 a 1023. `GetTrainerFlagId` mapeia essas vitórias em 0x4DD a 0x4E4. O PC de Elm usa essa ordem para recomendar o próximo desafio. Os ginásios podem ser enfrentados em outra ordem.
6. O registro do título de Hoenn leva `VAR_HOENN_STORY` a 18. O DJ em Goldenrod verifica a rede, o retransmissor e as oito vitórias antes do anúncio, que leva a 19. O epílogo usa `VAR_REGIONAL_REPORTS` para os relatórios e a escolha de homenagem. A conclusão regional é compartilhada com Hoenn. Não há uma segunda Liga independente de Johto nesta entrega.

## Evidências no mGBA

Os nomes abaixo correspondem a scripts em `games/super-fire-red/scripts/`. Rodar cada teste em uma cópia descartável da árvore compilada, com os recursos e cabeçalhos da mesma versão. Exemplo de invocação em Linux ou no contêiner.

```sh
python3 -B games/super-fire-red/scripts/test_johto_leader_battles.py /tmp/copia-de-teste --routes
python3 -B games/super-fire-red/scripts/test_johto_leader_battles.py /tmp/copia-de-teste
python3 -B games/super-fire-red/scripts/test_elm_leader_pc.py /tmp/copia-de-teste
```

| Teste | Evidência verificada |
|---|---|
| `test_johto_departure.py` | 278 comandos de Vermilion a Mr. Pokémon, com escolha de inicial, vitória sobre Silver e 10 batalhas selvagens vencidas. Kanto concluído e equipe reforçada na preparação. |
| `test_mystery_egg.py` | 12 cenários da pesquisa e do recebimento do ovo, incluindo recarga. |
| `test_rocket_radio.py` | Esconderijo e dois acessos à torre, 318, 86 e 78 entradas de controle. |
| `test_johto_relay.py` | 8 casos do painel, técnico, apresentadora e retomada. |
| `test_rocket_pair.py` | 2 recusas ao enfrentar a Rocket com apenas um Pokémon apto. |
| `test_rocket_invasion.py` | Duas vitórias em duplas, saída da torre e conferência dos registros após salvar e recarregar. |
| `test_red_gyarados.py` | 6 casos incluindo fuga, captura, PC, falta de espaço e Hardcore. |
| `test_dragons_den.py` e `test_dragon_broadcast.py` | 230 entradas até o santuário e de volta, mais 9 cenas da transmissão e da recompensa. |
| `test_johto_legends.py` e `test_johto_legend_ko.py` | 9 casos das feras, Ho-Oh e Lugia, mais 2 derrotas de Raikou com regras de persistência distintas. |
| `test_celebi.py` | 8 casos da sala em Tohjo Falls e do santuário em Ilex, incluindo fuga e trava durante a invasão. |
| `test_ampharos_walk.py` | 590 comandos em percurso contínuo do farol a Cianwood e de volta, com conferência dos três estados. |
| `test_johto_leader_battles.py --routes` | 8 trajetos iniciados na rua, passando pelos puzzles até a posição de interação de cada líder e voltando à rua. |
| `test_johto_leader_battles.py` | 8 batalhas reais em dupla com atributos de teste elevados, vitória e flag correspondente. O início de cada caso fica diante do líder. |
| `test_elm_leader_pc.py` | 10 respostas distintas em PT-BR, antes de Silver, com zero a sete vitórias e após a oitava. |
| `test_coast_broadcast.py`, `test_coast_beacon.py` e `test_backup_signal.py` | 10, 10 e 13 cenários regionais de rádio, farol e retransmissor. |
| `test_johto_leader_retry.py` | Duas batalhas em dupla contra Falkner (1016) na mesma sessão. Após perder com dois Pokémon a 1 HP, o jogador voltou ao Centro de Violet com a equipe curada e sem a flag de vitória. O teste reposicionou o jogador diante do líder e elevou os atributos para a segunda luta. A vitória marcou a flag. O percurso do Centro ao ginásio fica fora deste teste. |
| `test_joint_reports.py` e `test_homecoming.py` | 14 e 18 cenários de relatórios, homenagem e retomada. |

## Limites

Os testes usam uma ROM instrumentada e pontos iniciais preparados. Alguns cenários ajustam níveis, atributos, estágio da história, flags ou ações de captura. Esses resultados não validam a dificuldade nem comprovam uma partida única desde Pallet. A campanha integral em Normal e Hardcore permanece no backlog de balanceamento. Também ficam pendentes a revisão dos três iniciais em cada configuração de randomizer e a apresentação visual das insígnias de Johto na ficha do treinador.

Referência de cenário consultada no GitHub: [Lake of Rage do projeto pret/pokecrystal](https://github.com/pret/pokecrystal/blob/master/maps/LakeOfRage.asm). As verificações de estados e os resultados acima usam os scripts próprios do G World.
