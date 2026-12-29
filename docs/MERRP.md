# Pacote local Merrp

A etapa 88 usa a pasta `graphics` de uma cópia local de [PokemonSanFran/merrp](https://github.com/PokemonSanFran/merrp/tree/followers-expanded-id). Veja os [créditos](CREDITS.md). Os arquivos fornecidos, capturas e executáveis permanecem fora do Git. A release v0.6.0 não foi alterada.

## Preparação

Execute na raiz do projeto com Python e Pillow. Substitua o argumento pela pasta que contém `object_events`, `items`, `pokemon` e `field_effects`. Gere novamente o pacote para ativar as formas climáticas da etapa 104. O instalador continua aceitando o pacote de 440 registros com Castform neutro. Cada registro agora ocupa 3.140 bytes.

```sh
python scripts/prepare_merrp.py "/caminho/para/merrp/graphics"
make -C games/super-fire-red -f hack.mk gba
make -C games/super-fire-red -f hack.mk pc
```

O preparador gera `games/super-fire-red/output/partners.4bpp` e `games/super-fire-red/output/merrp/`. O build copia esses recursos para a árvore temporária. Repita a preparação após mudanças nas tabelas de itens. Sem o pacote local, o código conserva a cobertura anterior de 120 espécies com poses de 16×16 e 266 com ícones. Os dois itens regionais usam ícones genéricos nessa configuração.

## Conteúdo

- 386 espécies, 27 formas adicionais de Unown e três formas climáticas de Castform. São 416 folhas de 192×32, com dois quadros para cada direção de origem. O acompanhante usa a paleta normal ou shiny do Merrp conforme o Pokémon da equipe. O perfil direito é espelhado.
- Cinco NPCs usam as cores do FireRed. A grama tem cinco quadros e as setas brancas e douradas têm oito. Ondas e respingos equivalentes já tinham os mesmos pixels.
- Os 375 identificadores comuns conservam a lógica de G World. O Exp. Share continua ativável para o time inteiro. O Retro Mail custa 50. Os oito HMs têm ícone próprio.
- Emblema Magma (375) e Mapa Antigo (376) são itens-chave. O jogador pode voltar ao registro Magma ou ao diário da Mansão para recuperar uma entrega pendente. A posse não é exigida para liberar o transporte nem para retomar a história.
- A conversa com B + A inclui reações a poças, areia, grama, gelo, Ever Grande e Rota 112. Eventos, bandeiras e rotinas de Emerald não foram substituídos em bloco.

## Validação

O teste `test_follower_corner.py` usa `--bank regional-pack` em cópia descartável com o pacote instalado. A referência usa `--baseline` e o código da etapa 86 em outra cópia. Para montar a galeria, copie as pastas de cada espécie com os quadros 0 e 6 para `output/before87` e `output/checked87` e execute `python scripts/gallery_campaign87.py`.

A cobertura de 100% mede as espécies com poses no pacote. A [etapa 104](ETAPA_104.md) verificou as duas paletas, as formas disponíveis e a resposta dos passos em terrenos diferentes. A campanha contínua fica para o balanceamento.
