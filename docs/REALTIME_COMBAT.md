# Combate em tempo real no Pokémon G World

## Backlog sem previsão de implementação

A proposta de uma arena opcional 1 contra 1 permanece arquivada.
A expansão continua com o combate atual. Manter os combates por turnos como padrão e preservar
as batalhas duplas, o modo Hardcore, o multiplayer e os eventos especiais.
A pesquisa não modifica a ROM nem o formato do save.

## Referências

- [Emerald Arena](https://github.com/GBurgardt/pokemon-emerald-arena) permite
  mover, mirar, atacar e esquivar durante o combate. O [guia de compatibilidade](https://github.com/GBurgardt/pokemon-emerald-arena/blob/main/PLAY.md)
  limita a arena a encontros compatíveis. Duplas e link continuam por turnos.
  Cobertura de animações não garante que itens, habilidades e golpes funcionem.
- A [arquitetura](https://github.com/GBurgardt/pokemon-emerald-arena/blob/main/HOW-IT-WORKS.md)
  separa movimento, projéteis e navegação do cálculo de dano e da persistência.
  [Integração](https://github.com/GBurgardt/pokemon-emerald-arena/blob/main/game/native-engine.patch)
  e [controle da arena](https://github.com/GBurgardt/pokemon-emerald-arena/blob/main/game/overlay/src/realtime_arena.c)
  dependem de pokeemerald. Nosso código usa pokefirered. O patch não se aplica diretamente.
  A [licença MIT](https://github.com/GBurgardt/pokemon-emerald-arena/blob/main/LICENSE)
  cobre o código original indicado pelo autor. Não inclui a base de Emerald,
  a arte de Pokémon ou os demais recursos de terceiros.
- [Pokémon Crown](https://www.gamesradar.com/this-pokemon-romhack-is-basically-an-all-new-gba-rpg-with-modern-combat-and-online-features/)
  usa posicionamento em grade e execução automática. É uma referência para
  tática em equipe, com interação diferente do controle direto de um personagem.

## Restrições medidas

Na compilação GBA desta etapa, o linker apontou 16.693.812 bytes de ROM
em 32 MiB, 261.104 de 262.144 bytes de EWRAM e 29.824 de 32.768 bytes de
IWRAM. Sobram 1.040 bytes estáticos em EWRAM. A reserva inclui o heap
de 112 KiB definido em include/malloc.h. A memória dinâmica livre durante
a batalha ainda precisa ser medida. Espaço na ROM não garante memória para
sprites, colisões e efeitos simultâneos.

## Experimento proposto

1. Medir o pico de heap, sprites, VRAM, tempo de quadro e áudio durante
   a transição de campo. Reservar buffers temporários e liberá-los na saída.
2. Em src/battle_setup.c, selecionar apenas encontros selvagens comuns
   elegíveis no fluxo de StartWildBattle e DoStandardWildBattle. Manter a
   rota original antes da transição quando faltar memória ou cobertura.
3. Usar duas espécies com sprites direcionais existentes, um golpe de
   contato, um projétil e uma esquiva. A IA adversária usa distância e
   recarga. Não mapear velocidade de batalha diretamente para pixels.
4. Comparar vitória, fuga, derrota, troca, captura e retorno com o fluxo
   clássico. Verificar HP, PP, XP, dinheiro, itens e save ao reabrir.
   Um encontro precisa consumir uma única tentativa de captura. Qualquer
   falha de persistência impede habilitar o modo em campanha.
5. Testar em mGBA e hardware físico antes de avaliar cobertura maior.
   As duplas exigem quatro combatentes, seleção de alvos, coordenação
   do parceiro e mais efeitos simultâneos. Essa etapa continua em aberto.
