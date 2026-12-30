# Link e adaptador sem fio · revisão 139

A [#92](https://github.com/matheus013/pokemon-g-world/issues/92) distingue os recursos do adaptador de GBA (RFU) das [partidas via LAN e do cabo virtual](LINK_72.md).

| Entrada | GBA sem RFU | GBA com RFU detectado | Windows e Linux nativos |
|---|---|---|---|
| Sala de União no Centro Pokémon | O atendente informa que falta conexão e libera o jogador. | Após obter a Pokédex e passar pela verificação de Bad Egg, o jogador pode pedir informações, cancelar ou entrar. A entrada exige dois Pokémon fora de ovos, ausência de Enigma Berry na equipe e confirmação do save. | O atendente apresenta o aviso de três páginas e volta a responder após a conversa. A LAN não libera a sala. |
| Presente Misterioso no título | O menu depende da habilitação no save. A tentativa sem RFU exibe aviso. A ou B volta ao título. | Com o recurso habilitado, o jogo abre o menu de Presente Misterioso. | Com o recurso habilitado, o aviso de adaptador desconectado aparece. B retorna ao título. |

## Evidências

- A auditoria lê as condições em src/link.c, native/port.patch, data/scripts/cable_club.inc e src/main_menu.c. A coluna GBA descreve essas condições. Não houve teste físico ou distribuição de conteúdo.
- Nos executáveis de produção da revisão 138, scripts/test_native_rfu.py usa cópias temporárias de dois saves. A única alteração preparada é habilitar o recurso e recalcular a soma de verificação. Compara o foco, a mensagem e a animação de retorno com capturas revisadas, além de exigir saves inalterados. Passaram 12 verificações em inglês e PT-BR no Windows e Linux.
- A cena union-rfu usa uma compilação de teste com início no Centro de Viridian e Pokédex habilitada. O teste conversa com a atendente, verifica o identificador da fala, percorre três páginas e reabre a conversa. A cena passou no Windows (referência eea3111c) e Linux (de8917e8). As oito capturas de cada plataforma coincidiram em RGB. A inspeção visual conferiu o texto nos dois idiomas. Não exercita a entrada numa sala com adaptador.
- Não há suporte a RFU nativo. Pokémon Jump, Dodrio Berry Picking e Berry Crush usam a implementação LAN própria. Uma sala acessível no GBA não garante um participante remoto ou um presente disponível.

## Repetição

Na pasta games/super-fire-red, use os respectivos caminhos de dois saves de QA com equipe. Execute o preparo da cena no Linux com o cache da mesma compilação e rode o teste na plataforma de destino. Troque linux por windows para o PC Windows.

~~~sh
python3 scripts/test_native_rfu.py --platform linux --en teste-en.sav --ptbr teste-pt.sav
python3 scripts/test_native_campaign_hints.py --platform linux --prepare --scenes union-rfu --out output/native-union139
python3 scripts/test_native_campaign_hints.py --platform linux --run --scenes union-rfu --out output/native-union139
~~~
