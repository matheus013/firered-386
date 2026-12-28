# Interiores de Johto e Hoenn

Cada percurso usa uma cópia descartável da compilação de GBA no mGBA.
Os testes preparam a posição inicial, o idioma, a equipe e o inventário.
Quando o ponto de partida é a rua, o teste atravessa portas e escadas
pelos controles do jogo. A campanha completa e a migração de saves antigos
continuam sem validação.

## Pontos de interesse

| Local | O que foi verificado | Limite |
|---|---|---|
| Devon em Rustboro | Cinco funcionários nos três andares. Quatro percursos desde a rua com 509 e 510 EVs nos dois idiomas. A segunda conversa não entrega a fita novamente. | Sem recarregar o save. A missão de entregas ainda falta. |
| Casa do Sr. Pokémon | Oito visitas desde a Rota 30. Placa, diário e quatro faixas de amizade nos dois idiomas. | Sem missão do ovo. |
| Loja de Lilycove | Dez balcões, diretório, elevador e duas máquinas de bebidas. Compra do primeiro item de cada balcão em ambos os modos e idiomas, com retorno à rua. | O quinto andar vende doze tipos de papel de carta. As bases secretas e decorações estão pendentes. |
| Lavaridge | Passagem da rua pelo Centro até as águas termais e volta. Loja de ervas com Rare Candy no Hardcore. | O banho não restaura HP. |
| Slateport e Lilycove | Sete cenários em cada idioma com balsa gratuita após a Liga, cancelamento, bloqueio e visita ao motel. Cinco regressões da balsa de Vermilion. | O motel não cura a equipe. As ilhas Sevii não foram verificadas individualmente. |
| Rota 119 | Casa e dois andares do Instituto do Clima. Consulta com e sem Surf. Compras das TMs 18, 11, 07 e 37. | Sem evento de Castform. |
| Rotas 104, 114, 116, 123 e 124 | Sete interiores e quinze casos por idioma. Duas lojas, PC de Lanette e troca de quatro cores de fragmentos por pedras. Inclui mochila cheia e recusa da primeira cor. | Sem navegar com Briney. A passagem do pesquisador está bloqueada. |
| Goldenrod e Olivine | Troca de vale por bicicleta, café e PC de Bill. 28 percursos com recusa, bloqueio, conversa e terminal. | O teste do PC verifica abertura e fechamento. Falta mover Pokémon entre caixas. |
| Violet, Goldenrod e Olivine | Torre Bellsprout, Torre de Rádio e Farol com três pisos cada. Doze subidas e descidas com duas respostas possíveis no topo. | Versões compactas, sem batalhas nem recompensas. |
| Azalea, Violet e Goldenrod | 48 casos na escola, na casa de Kurt e na floricultura. | Kurt vende cinco bolas. Não fabrica bolas de Apricorn. |

## Serviços e residências

- As 22 casas comuns de Johto reutilizam três plantas mobiliadas. A residência
  da Rota 30 com o Sr. Pokémon é separada.
- Em Hoenn, 48 moradores foram visitados nos dois idiomas. Outros quatro
  serviços permitem reaprender um golpe em Fallarbor, apagar um golpe em
  Lilycove, consultar a amizade em Verdanturf e abrir o avaliador de nomes em
  Slateport. O teste do avaliador foi cancelado antes de confirmar o apelido.
- Rustboro tem uma escola com perguntas e cinco apartamentos. O estaleiro de
  Slateport tem dois pisos. O fã-clube responde à Fita de Esforço.
- O teste de acompanhantes verificou 163 posições e o menu do elevador. Inclui
  o motel, o terraço de Lilycove e a casa do Sr. Pokémon. Não cobre todos os
  quadros das transições.

## Como repetir

Na raiz do repositório, execute `python -B -m unittest scripts.test_region_warp_graph scripts.test_hoenn_doors`.
O teste confere os índices e as coordenadas dos destinos. Duas passagens
da Seafloor Cavern voltam à entrada e uma no quarto de New Bark aponta ao
próprio mapa. Essas três exceções são explícitas. A verificação estrutural
não prova que os caminhos estejam livres de obstáculos.

Na pasta `games/super-fire-red/scripts`, use uma compilação descartável
separada por execução. Os scripts instrumentam os fontes da cópia.

```sh
python3 -B test_devon_services.py "$BUILD_DEVON" --tour --ptbr
python3 -B test_lilycove_shops.py "$BUILD_LOJA"
python3 -B test_lavaridge_spring.py "$BUILD_TERMAS"
python3 -B test_hoenn_ports.py "$BUILD_BALSAS"
python3 -B test_johto_towers.py "$BUILD_TORRES"
```
