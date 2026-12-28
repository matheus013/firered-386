# Route 108 — persistência do Rare Candy

O objeto oculto fica na pedra em (38,14), com elevação 3. A partir da margem em
(38,13), vire para baixo e pressione A. A coleta entrega uma unidade e grava a
flag `FLAG_HIDDEN_ITEM_HOENN_ROUTE108_RARE_CANDY`, de valor 0x4A7. O índice
relativo 191 cabe nos oito bits usados pelos itens ocultos. O item não integra
a lista de itens renováveis.

## Como reproduzir

Na raiz do projeto, use o ambiente Linux de testes com agbcc em
`~/.cache/firered-386/agbcc`, as ferramentas da build GBA, libmgba e libpng.

```sh
python3 scripts/test_region_hidden_items.py
REGION_CANDY_ONLY=1 python3 -u games/super-fire-red/scripts/test_region_pilot_maps.py
```

A opção executa dois cenários da Route 108 e seis da Route 109 em uma cópia isolada. A
saída fica em `games/super-fire-red/output/tests/region-candy/`. O arquivo
`results.json` identifica os casos por nome, mesmo que a numeração mude.

## Evidência no mGBA

| Caso | Resultado observado |
|---|---|
| Disponível, caso 404 | A interação adicionou exatamente um Rare Candy à mochila e ativou a flag. |
| Salvar e continuar | O teste salvou pelo mecanismo normal, removeu o item, limpou a flag e zerou a localização em RAM. Após carregar e executar Continue, o jogador voltou à Route 108 em (38,13), com uma unidade e a flag ativa. |
| Interagir novamente | A segunda tentativa não abriu o diálogo nem duplicou o item. O jogador manteve o controle. |
| Já recolhido, caso 405 | Em outro cenário, a flag previamente ativa impediu a coleta mesmo com a mochila sem Rare Candy. |

As capturas locais `map-case404-step0.png`, `map-case404-step1.png` e
`map-case404-step2.png` mostram, respectivamente, a coleta, o retorno pelo
Continue e a tentativa seguinte. Os bytes 96–109 de `observations.available.result`
registram salvamento, remoção, limpeza, carregamento, localização, quantidade,
flag e controle do jogador. Os bytes 110–117 contêm os dois hashes da área
visível. O mesmo valor 0xC2CAB062 apareceu antes e depois nos 210 blocos.

A primeira execução revelou que o teste antigo chamava `TrySavingData` sem
o `SaveMapView` usado pelo menu. O cenário voltava com blocos cinza apesar
de recuperar a mochila corretamente. A instrumentação passou a preparar a
área visível como o menu de pausa e a conferir sua restauração.

O teste usa as rotinas de gravação e carregamento no mesmo processo do mGBA.
Ele não cobre reinicialização do emulador, transferência de arquivo entre
dispositivos, navegação pelos menus ou viagem até a ilha.

## Itens ocultos da Route 109

O gerador reproduz os seis pontos do
[mapa de referência de Emerald](https://github.com/pret/pokeemerald/blob/731ad5bfd6e6f265508d0efcca0ba42f9dcf5881/data/maps/Route109/map.json).
Cada ponto possui uma flag própria, inclusive as três Heart Scales.

| Caso | Item | Local | Flag |
|---|---|---|---|
| 429 | Revive | 16,23 | 0x4A8 |
| 430 | Heart Scale | 33,5 | 0x4A9 |
| 431 | Great Ball | 9,10 | 0x4AA |
| 432 | Ether | 28,20 | 0x4AB |
| 433 | Heart Scale | 13,16 | 0x4AC |
| 434 | Heart Scale | 8,42 | 0x4AD |

Os seis casos passaram no mGBA. Cada um começa em uma célula adjacente
na mesma elevação, aciona o evento com A e confirma uma unidade do item e a
flag de coleta. O teste de salvar e continuar permanece restrito à Route 108.
As capturas do caso 430 mostram a praia antes da interação em
`map-case430-step1.png`, a descoberta em `map-case430-step0.png` e o
retorno à praia em `map-case430-step2.png`. Os arquivos ficam no diretório
local de resultados indicado acima. A etapa 0 conserva a convenção da suíte
para a captura de diálogo.
