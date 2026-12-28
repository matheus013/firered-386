# Travessia de Dewford a Slateport e volta

O teste começa na saída do Centro de Dewford, em (2, 11). O carregador de Novo Jogo
posiciona o personagem uma vez. A partir daí, o mGBA envia comandos de direção e
confirmação. O teste compara mapa, coordenadas e estado de Surf com a posição
esperada após cada movimento. O personagem entra no Centro de Slateport, sai pela
porta e volta até a frente do Centro de Dewford na mesma sessão. O mGBA
completou os 506 comandos, com 16 capturas e sem reposicionar o personagem.

A preparação fornece Blastoise no nível 100 com Surf, a quinta insígnia, Repel e
treinadores de rota já vencidos. A execução cobre a navegação em uma viagem de
retorno. A variante abaixo testa encontros ativos. Ambas começam com os
requisitos de Surf já disponíveis.

| Passo previsto | Local | Coordenadas | Estado |
|---:|---|---|---|
| 0 | Dewford | 2, 11 | Em terra |
| 19 | Dewford | 19, 9 | Surf |
| 20 | Route 107 | 0, 9 | Surf |
| 82 | Route 108 | 0, 9 | Surf |
| 142 | Route 109 | 0, 49 | Surf |
| 184 | Route 109 | 16, 23 | Em terra |
| 212 | Slateport | 20, 59 | Em terra |
| 253 | Interior do Centro | 7, 8 | Em terra |
| 254 | Centro Pokémon de Slateport | 19, 20 | Em terra |
| 295 | Route 109 | 20, 0 | Em terra |
| 323 | Route 109 | 16, 24 | Surf |
| 365 | Route 108 | 59, 9 | Surf |
| 425 | Route 107 | 59, 9 | Surf |
| 487 | Dewford | 19, 9 | Surf |
| 488 | Dewford | 19, 10 | Em terra |
| 506 | Centro Pokémon de Dewford | 2, 11 | Em terra |

O planejador evita a área de deslocamento dos NPCs móveis. Por isso, a aproximação
à praia usa dois passos a mais que o caminho mínimo com NPCs parados.

## Como reproduzir

Na raiz do projeto, em Linux com o compilador agbcc do projeto já preparado
em `~/.cache/firered-386/agbcc`, execute os comandos abaixo. No Debian 12,
o teste usa Python 3, build-essential, binutils-arm-none-eabi, libpng-dev,
libmgba-dev, pkg-config, flex e bison. Para preparar o compilador em uma
instalação nova, execute na raiz do repositório Linux com o cache ainda vazio.

```sh
mkdir -p ~/.cache/firered-386
cp -a games/super-fire-red/tools/agbcc ~/.cache/firered-386/
(cd ~/.cache/firered-386/agbcc && bash build.sh)
```

Para executar a verificação de geometria e a viagem no mGBA, use

```sh
python3 -m unittest discover -s scripts -p 'test_region_coast.py'
python3 games/super-fire-red/scripts/test_dewford_journey.py
```

Os registros ficam em `games/super-fire-red/output/tests/dewford-journey/`.
Confira o estado final em `results.json`, o retorno do emulador em
`emulator.log` e as capturas dos pontos de passagem. A ROM instrumentada
fica em uma pasta temporária separada da versão distribuída.

As capturas locais `coast-case1-step8.png`, `coast-case1-step10.png` e
`coast-case1-step15.png` mostram a saída de Slateport, a segunda ativação de
Surf e o retorno a Dewford. A leitura do índice de comando para verificar a
animação na memória de vídeo usa 16 bits, distinguindo os passos 90 e 346.

## Travessia com encontros e treinadores ativos

```sh
DEWFORD_ACTIVE=1 python3 games/super-fire-red/scripts/test_dewford_journey.py
```

O teste começa sem Repel e sem marcar treinadores como vencidos. A equipe
preparada inclui Blastoise e Mewtwo no nível 100. O teste usa A para avançar
diálogos e atacar. Quando o PP de Swift termina mesmo com a Leppa Berry,
o direcional seleciona Confusion no menu. A velocidade do texto está no máximo,
as animações de batalha estão desligadas e a troca está no modo Set.

Na Rota 107 o personagem vira para o norte uma casa antes para deixar espaço
ao nadador. Na Rota 109 passa por (16, 13), a oeste do cruzamento onde três
treinadores podem cercá-lo. Essas escolhas alteram apenas o caminho de teste.
O percurso mede a continuidade da viagem e a retomada após combates. O nível
da equipe impede avaliar o equilíbrio de uma campanha comum.

O mGBA completou os 514 movimentos na mesma sessão. Entrou no Centro de
Slateport no passo 257 e voltou a Dewford (2, 11) no passo 514. Foram 22
vitórias, sendo 9 contra treinadores e 13 contra selvagens. O teste exige
ao menos um combate de cada categoria, vitória em todos os combates, as
16 capturas de viagem e uma captura por batalha. A quantidade de encontros
pode variar com a sequência aleatória.

Em `games/super-fire-red/output/tests/dewford-active/`, consulte `results.json`,
`emulator.log`, `coast-case1-battle0.png` (selvagem), `coast-case1-battle1.png`
(treinador), `coast-case1-step7.png` (Centro) e `coast-case1-step15.png` (volta).

## Acompanhante e montaria

O primeiro Pokémon da equipe aparece depois de um passo válido a pé em
cidades e rotas. O sprite acompanha a posição anterior do jogador e não
ocupa a lista de NPCs. Ele desaparece durante o Surf, em interiores, em
cavernas e durante transições. Ovos não aparecem.

Surf usa o Pokémon escolhido para a ação e reaproveita os dois quadros
do ícone da equipe. A montaria usa uma paleta própria. Se faltar espaço
para a paleta, o sprite padrão permanece disponível. O índice da equipe
não é gravado no save. Ao reconstruir a montaria sem seleção válida, o
jogo procura o primeiro Pokémon que conheça Surf. A arte ainda não possui
animações distintas para cada direção.

Execute na raiz, com o mesmo ambiente Linux da travessia.

```sh
python3 games/super-fire-red/scripts/test_party_follower.py
DEWFORD_ACTIVE=1 python3 games/super-fire-red/scripts/test_party_follower.py
python3 games/super-fire-red/scripts/test_surf_mount.py
DEWFORD_ACTIVE=1 python3 games/super-fire-red/scripts/test_surf_mount.py
```

O teste de montaria usou Lapras no segundo slot, com Pikachu em primeiro
na viagem de controle e Mewtwo em primeiro na viagem ativa. O mGBA
completou 506 e 514 movimentos, respectivamente. O teste verificou os
quadros da montaria após cada movimento concluído na água. A viagem ativa
terminou com 22 vitórias. Não foi testada uma recarga de save em alto-mar.

## Sprites direcionais em terra

A primeira etapa usa as 27 espécies cujas folhas de campo do projeto
têm três vistas distintas de 16×16. A vista lateral é espelhada para a
direita. Nas curvas o acompanhante termina o deslocamento anterior antes
de olhar para o jogador. Durante o passo o corpo sobe um pixel e depois
volta à posição de repouso. As outras espécies usam o ícone de dois quadros,
com orientação lateral e mudança de quadro vinculada ao deslocamento.

O teste com Pikachu e Lapras verifica as quatro direções no mGBA, incluindo
a escolha do quadro e a inversão horizontal. Foram 506 comandos. A viagem
com Mewtwo e Blastoise também passou com 514 comandos e 22 vitórias.
A cobertura não equivale a animações individuais de caminhada para as 386 espécies.

```sh
FOLLOWER_DIRECTIONS=1 python3 games/super-fire-red/scripts/test_party_follower.py
```
