# Passos e curvas do acompanhante em terra

## Famílias de tipo Planta

As famílias de Oddish, Bellsprout, Hoppip, Sunkern, Lotad, Seedot e Cacnea somam 20 novas espécies e 60 poses. A cobertura atingiu 99 de 386 espécies (25,6%). Restam 287 com ícones. O perfil é espelhado e os pés ainda não têm quadros independentes.

O teste `test_follower_corner.py --bank garden` verificou 640 amostras em 40 execuções antes e depois. O gerador local `scripts/gallery_campaign77.py` incorpora os PNGs das capturas em HTML para abrir offline. Os arquivos locais de imagem são necessários para gerar a galeria.

## Famílias das primeiras rotas

Rattata, Raticate, Sentret, Furret, Poochyena, Mightyena, Zigzagoon, Linoone, Sandshrew, Sandslash, Persian e Pidgeotto ganharam poses direcionais. A cobertura chegou a 79 das 386 espécies. Outras 307 usam ícones.

O teste `test_follower_corner.py --bank routes` avaliou 384 amostras em 24 execuções antes e depois. Cada espécie tem três desenhos de 16 × 16 pixels. O perfil espelhado representa a quarta direção. Faltam quadros separados para os pés.

## Togepi, Eevee e famílias relacionadas

Togepi, Togetic, Pichu, Raichu, Cleffa, Clefable, Igglybuff, Eevee, Vaporeon, Jolteon, Flareon, Espeon e Umbreon receberam 39 poses. A cobertura chegou a 67 de 386 espécies. Outras 319 ainda usam ícones. O teste `test_follower_corner.py --bank families` verificou 416 amostras de movimento em 26 execuções antes e depois da mudança. Os perfis são espelhados e os pés ainda não têm quadros separados.

## Famílias de Johto e Hoenn

As 18 espécies das famílias de Chikorita, Cyndaquil, Totodile, Treecko, Torchic e Mudkip ganharam 54 poses. As três regiões somam 54 espécies direcionais e 332 representadas por ícones. As poses usam 16 × 16 pixels, perfil espelhado e a paleta de cada ícone. Faltam quadros independentes para os pés.

O teste `test_follower_corner.py --bank new-starters` verificou 576 amostras antes e depois. Sentret teve 16 amostras de regressão. A compactação da tabela e a retirada de animação obsoleta pouparam 9.644 bytes em relação à primeira implementação deste lote.

## Famílias de Kanto

As nove formas dos iniciais de Kanto agora têm sprites direcionais. Ivysaur, Venusaur, Charmeleon, Charizard, Wartortle e Blastoise acrescentaram 18 poses. A cobertura chegou a 36 de 386 espécies (350 com ícones). O mGBA registrou 192 amostras em 12 execuções na curva de Dewford, mais 16 para verificar Cyndaquil. Os perfis usam espelhamento e os pés ainda não têm quadros separados.

## Iniciais de Kanto

Bulbasaur, Charmander e Squirtle usam desenhos de 16 × 16 pixels com as paletas dos próprios ícones. O jogo escolhe frente, costas ou perfil e espelha o perfil para o outro lado. O movimento de cada passo usa a animação do grupo de cada espécie. Ainda faltam poses independentes para os dois pés.

O primeiro lote atingiu 30 de 386 espécies. Em Dewford, sete execuções de `test_follower_corner.py` no mGBA registraram 112 amostras, incluindo os três pares antes/depois e uma regressão com Charmeleon, que ainda usa ícone. A verificação automática de cobertura confere atribuição e quadros distintos. Naquele lote, 356 espécies ainda usavam ícones.

O acompanhante segue as casas por onde o jogador passou. Em uma curva de
90 graus, começa a olhar na nova direção quando faltam quatro pixels para
o fim da passada. As coordenadas seguem o trajeto ortogonal. Os sprites de
campo disponíveis repetem a pose parada para os dois pés. A animação usa
a distância percorrida para subir um pixel, depois dois e voltar ao solo.
A altura máxima anterior era de um pixel. As folhas e paletas permanecem
inalteradas.

## Comparação no mGBA

Em Dewford, o teste prepara Pikachu junto ao jogador em (2, 7), caminha
três casas para a direita e uma para cima, até (5, 6). A instrumentação
registra 16 distâncias durante a curva e solicita oito capturas. O número
em cada arquivo indica quantos pixels faltam para terminar a passada.
Em `motion.json`, cada amostra registra os deslocamentos X e Y relativos
ao treinador, o índice da pose e o espelhamento horizontal.

| Pixels restantes | Antes | Depois |
|---:|---|---|
| 8 | Lateral, altura 1 | Lateral, altura 2 |
| 2 | Lateral, altura 0 | Norte, altura 1 |
| 0 | Norte, no solo | Norte, no solo |

Para repetir, use Linux com agbcc, gcc, libmgba e libpng. O parâmetro
`BUILD` deve apontar para uma cópia **descartável** já configurada para
compilar o jogo. O script altera os arquivos C de teste apenas nessa cópia.

```sh
git show 56ce7b4:games/super-fire-red/src/party_follower.c > /tmp/old-follower.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/coast-before --baseline --source /tmp/old-follower.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/coast-after
```

As duas execuções passaram. Compare `corner-case1-step2.png` nas duas
pastas. A curva cobre uma esquina andando com Pikachu. Corrida, outras
espécies e todas as direções de curva exigem validação visual própria.

A regressão de Dewford a Slateport e volta com Pikachu e Lapras também
passou em 506 comandos, com 16 capturas. O teste registrou as quatro
direções em terra e confirmou a retirada do acompanhante em Surf e
no Centro Pokémon. Para repetir em um ambiente de build com agbcc em cache:

```sh
FOLLOWER_DIRECTIONS=1 python3 games/super-fire-red/scripts/test_party_follower.py
```

## Curva com ícones de duas poses

As espécies sem folha direcional mantêm a última orientação horizontal
quando seguem para norte ou sul. Antes, o ícone se virava para oeste
mesmo vindo do leste. A primeira pose sobe um pixel enquanto faltam
de 14 a 9 pixels para terminar o passo. A segunda retorna à altura normal.
As imagens originais permanecem intactas e continuam sem vista de costas.

No mesmo percurso de Dewford, o mGBA registrou 16 posições e oito
capturas por execução. Em `corner-case1-step2.png`, Charmander agora
continua olhando para a direita. Em `corner-case1-step12.png`, ele está
um pixel acima da posição anterior. A regressão com Pikachu passou
com os mesmos valores de posição e direção da versão anterior.

```sh
git show cdc9d5e:games/super-fire-red/src/party_follower.c > /tmp/old-icon.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg22-before --icon --baseline --source /tmp/old-icon.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg22-after --icon
```

## Saudação ao olhar para o acompanhante

Quando o treinador para e vira para o acompanhante, o Pokémon dá um salto
de quatro pixels. O salto só se repete após desviar o olhar e voltar a
encará-lo. O movimento é visual e não ocupa outra célula do mapa.

Em Dewford, o teste do mGBA vira o treinador duas vezes pelo direcional e
confere a altura em cada atualização, inclusive o repouso entre os saltos.
Pikachu e Charmander passaram, assim como as duas regressões da curva.
Compare `corner-case1-step18.png` em cada pasta. Execute em uma cópia de
compilação descartável.

```sh
git show 7bb69b3:games/super-fire-red/src/party_follower.c > /tmp/hg23-old.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg23-before --greeting --baseline --source /tmp/hg23-old.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg23-after --greeting
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg23-icon --greeting --icon
```

## Acompanhante em repouso

Após 96 atualizações sem caminhar, os acompanhantes com sprites direcionais
olham para um lado por 20 atualizações, voltam para o treinador por 12 e
olham para o outro lado por 20. O ciclo tem 256 atualizações. O movimento
é interrompido ao caminhar ou ao virar para o Pokémon para cumprimentá-lo.
Os ícones de duas poses conservam a animação anterior.

O teste no mGBA registra 80 amostras em Dewford, uma a cada duas atualizações.
As capturas em 106 e 138 mostram as duas direções de Pikachu. As posições
da curva e as duas saudações foram verificadas com Pikachu e Charmander.
Use uma cópia descartável já compilada.

```sh
git show 9d3645a:games/super-fire-red/src/party_follower.c > /tmp/hg24-old.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg24-before --idle --baseline --source /tmp/hg24-old.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg24-after --idle
```

## Flutuação de acompanhantes

Magnemite, Magneton, Gastly, Haunter, Koffing, Weezing, Misdreavus, Mew,
Celebi, Lunatone, Solrock, Baltoy, Claydol, Castform, Duskull, Chimecho e
Jirachi usam um ciclo de flutuação de 64 atualizações. A posição vertical
varia de um a quatro pixels acima da trilha. Caminhar e parar preservam a
fase do ciclo. Os dois quadros do ícone original são alternados a cada 16
atualizações, sem alterar a colisão ou os gráficos armazenados.

Em Dewford o mGBA registrou 80 posições de Magnemite antes e depois.
A verificação cobre os extremos, a repetição após 64 atualizações e a
variação máxima de um pixel entre duas posições consecutivas em repouso.
A captura 44 mostra o ponto alto. Use uma cópia descartável compilada.

```sh
git show 954e487:games/super-fire-red/src/party_follower.c > /tmp/hg25-before.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg25-before --hover --baseline --source /tmp/hg25-before.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg25-after --hover
```

## Dois saltos em repouso

Pidgey, Pidgeot, Spearow e Fearow dão dois saltos após 24 atualizações
parados. O primeiro alcança cinco pixels e o segundo, três. Entre eles
há cinco atualizações no chão. A animação usa a folha direcional anterior
e mantém as coordenadas da trilha. O início de uma caminhada ou de uma
saudação cancela a sequência.

O mGBA registrou 80 alturas e 40 capturas de Pidgey em Dewford por versão.
As capturas 30 e 44 mostram os dois saltos. A comparação visual cobre
Pidgey, sem medições individuais das outras três aves. Use uma cópia
descartável compilada.

```sh
git show ee7d6d04:games/super-fire-red/src/party_follower.c > /tmp/hg26-before.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg26-before --bird --baseline --source /tmp/hg26-before.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg26-after --bird
```

## Giro em repouso

Clefairy, Jigglypuff e Wigglytuff dão uma volta no próprio eixo após 32
atualizações em repouso. O giro ocupa 24 atualizações com um salto de até
quatro pixels. Usa as poses direcionais existentes e a orientação espelhada
para leste. O acompanhante mantém a posição no mapa e interrompe o giro
quando começa a caminhar ou a cumprimentar o jogador.

O teste isolado no mGBA usa uma curva para o norte em Dewford. Foram
verificadas 80 combinações de pose e altura e 40 capturas por execução,
com as três espécies e uma referência anterior de Jigglypuff. As capturas
36, 44 e 52 mostram as vistas leste, sul e oeste. A validação não cobre
todas as orientações iniciais. Use uma compilação descartável.

```sh
git show 626afd98:games/super-fire-red/src/party_follower.c > /tmp/hg27-pre.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg27-before --twirl jigglypuff --baseline --source /tmp/hg27-pre.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg27-after --twirl jigglypuff
```

## Passo lateral em repouso

Meowth, Nidoran♀, Nidoran♂ e Nidorino dão um passo de até 4 pixels para o lado, olham de volta e retornam à posição inicial no quadro 64. O salto de 2 pixels na ida e na volta afeta apenas o desenho do acompanhante. A trilha e as colisões permanecem iguais.

Em Dewford, com o jogador parado olhando para o norte, o teste no mGBA verifica posição, altura e direção durante 80 atualizações para cada uma das quatro espécies. As capturas 44, 54 e 70 mostram a saída, a virada e o retorno. As outras orientações ainda precisam de validação visual. Também passaram as regressões de giro, salto duplo, flutuação, repouso, saudação e curva.

```sh
git show aba5be94:games/super-fire-red/src/party_follower.c > /tmp/hg28-pre.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg28-before --peek meowth --baseline --source /tmp/hg28-pre.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg28-after --peek meowth
```

## Treino em repouso

Machop, Machoke, Poliwrath e Cubone fazem dois saltos curtos de treino, um para cada lado, com elevação de até três pixels. A posição do acompanhante no mapa não muda. O desenho volta a olhar para o treinador entre os saltos e após o segundo pouso.

Em Dewford, com o jogador olhando para o norte, a opção --spar confere 80 pares de direção e altura por espécie. Os quadros 36, 52 e 66 mostram o primeiro salto, o segundo e o retorno ao repouso. A inspeção visual das outras orientações segue pendente.

~~~sh
git show ec7d9172:games/super-fire-red/src/party_follower.c > /tmp/motion30-pre.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg30-before --source /tmp/motion30-pre.c --baseline --spar machoke
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg30-after --spar machoke
~~~

## Balanço lateral em repouso

Psyduck, Slowpoke, Slowbro e Seel dão dois passos lentos, primeiro para um lado e depois para o outro. O desenho se desloca até três pixels na lateral e um pixel para cima durante a passada. A posição lógica e a trilha permanecem intactas.

O teste --waddle mede 80 amostras de posição, altura e direção por espécie em Dewford, com o jogador olhando para o norte. As capturas 40 e 60 mostram os dois lados e a 74 mostra o retorno. As demais orientações ainda precisam de inspeção visual.

~~~sh
git show 16b9a76f:games/super-fire-red/src/party_follower.c > /tmp/hg31-pre.c
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg31-before --source /tmp/hg31-pre.c --baseline --waddle psyduck
python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" output/hg31-after --waddle psyduck
~~~

## Salto lateral nas quatro direções

Pikachu, Chansey, Kangaskhan e Doduo olham para a direita, dão um salto lateral curto e retornam com um salto menor. A altura acompanha a vertical da tela. O lado do salto acompanha o sentido da última passada. O efeito altera apenas o desenho e é interrompido ao retomar o movimento ou cumprimentar o acompanhante.

Em Dewford o teste --bound verificou 80 amostras de deslocamento e orientação por combinação das quatro espécies com as quatro direções. A posição de repouso voltou ao normal após o salto. Para Pikachu também foram registradas as quatro direções na versão anterior. As capturas 42, 58 e 74 mostram a ida, a volta e o repouso. A inspeção visual cobriu as quatro direções de Pikachu e a orientação norte das outras três espécies.

~~~sh
git show d0dae22f:games/super-fire-red/src/party_follower.c > /tmp/hg32-pre.c
for dir in north south east west; do
  python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" "output/hg32-before/$dir" --source /tmp/hg32-pre.c --baseline --bound pikachu --direction "$dir"
  python3 games/super-fire-red/scripts/test_follower_corner.py "$BUILD" "output/hg32-after/$dir" --bound pikachu --direction "$dir"
done
~~~

## Iniciais de Kanto, Johto e Hoenn

As 27 espécies dessas nove famílias usam os dois quadros de ícone originais. Durante uma pausa, as famílias de Planta balançam para os lados, as de Fogo dão dois saltos de alturas diferentes e as de Água acompanham uma onda curta. A orientação horizontal vem do último deslocamento. As imagens desses ícones continuam sem uma vista traseira exclusiva.

O teste test_starter_motion.py começa na praia de Dewford. Em cada execução, o jogador dá um passo à direita e outro para cima, usa Surf, cruza a divisa da Rota 107, retorna, desembarca e volta ao ponto inicial. O grupo de teste contém um Blastoise com Surf em segundo lugar. Os treinadores e encontros estão desativados. As asserções comparam posições, quadros e orientação em repouso, ausência do acompanhante terrestre em três pontos na água e alinhamento do primeiro quadro em terra.

O teste completo usa 80 amostras por espécie, inclui Rattata como controle e interrompe a pausa após 55 amostras em três casos extras, com Treecko, Torchic e Mudkip. A referência rápida restringe os casos de 80 amostras ao trio de Kanto e ao controle.

~~~sh
git show 67dd347f:games/super-fire-red/src/party_follower.c > /tmp/hg33-pre.c
python3 games/super-fire-red/scripts/test_starter_motion.py "$BUILD" /tmp/ref33 --quick --baseline /tmp/hg33-pre.c
python3 games/super-fire-red/scripts/test_starter_motion.py "$BUILD" /tmp/current33
~~~

A opção --quick --portraits testa os três iniciais de Kanto e o controle em uma praça de Dewford onde os telhados não encobrem o acompanhante. Nos passos 38 e 58 aparecem as duas metades do movimento, e o passo 74 registra o retorno. Um cumprimento reinicia o ciclo dos ícones em terra para o acompanhante não retomar um salto pela metade.

## Voo de ícones e bordas de telhados

No voo de Taillow, Swellow, Wingull, Swablu, Murkrow, Noctowl, Zubat, Golbat e Crobat, cada pose dura 16 quadros. Butterfree, Beedrill, Venomoth, Ledyba, Ledian, Yanma, Beautifly, Dustox, Ninjask, Masquerain, Volbeat e Illumise alternam a cada oito quadros. As poses usam os dois quadros originais. O movimento continua ao andar e tocar uma curva. A elevação fica limitada à metade ao seguir rumo norte, inclusive durante o giro, e dá lugar à saudação ao virar para o acompanhante.

A seleção usa uma tabela fixa na ROM. As duas compilações descartáveis equivalentes sem instrumentação tiveram os mesmos 261.104 bytes de EWRAM e 29.824 de IWRAM. A ocupação da ROM passou de 16.699.916 para 16.700.352 bytes, acréscimo de 436 bytes. Não há novos slots de sprite ou paleta. A validação conferiu os intervalos de troca de pose, sem medir FPS ou tempo de CPU em hardware.

Em Dewford, o teste test_follower_flight.py executou 25 percursos junto ao telhado e mais 25 na praça. Foram 88 amostras de pose e altura para cada espécie nova em cada percurso, com passos durante o ciclo e saudação ao virar, seguida de A e retomada do movimento. O acompanhante é cosmético e não abre uma conversa. Doduo, Rattata, Natu e Magnemite mantiveram os mesmos registros das duas referências de seis casos. A inspeção de Taillow e Butterfree mostrou que o telhado continua cobrindo parcialmente o ícone no canto, como na versão anterior. A praça permite ver o ciclo sem esse obstáculo.

~~~sh
git show a75661d6:games/super-fire-red/src/party_follower.c > /tmp/flight-pre.c
python3 games/super-fire-red/scripts/test_follower_flight.py "$BUILD" /tmp/flight-before --quick --baseline /tmp/flight-pre.c --plaza
python3 games/super-fire-red/scripts/test_follower_flight.py "$BUILD" /tmp/flight-after --reference /tmp/flight-before/emulator.log --plaza
~~~

Retire --plaza dos dois comandos para repetir junto ao telhado. Os passos 20 e 22 mostram o avanço e a curva. Os passos 23 e 24 mostram o repouso e a saudação.

## Ajuste junto ao beiral

Ao passar de lado sob uma borda em primeiro plano sobre solo comum ou areia, o acompanhante pode subir até quatro pixels dentro do próprio quadrado. A verificação exige bloqueio logo abaixo e área livre acima, sem água ou outro personagem. A sondagem ocorre ao mudar de quadrado e o deslocamento varia até um pixel por quadro. A profundidade do sprite e o caminho lógico permanecem intactos. A parte coberta pelo telhado continua corretamente escondida.

No mGBA o roteiro de voo foi ampliado para os dois sentidos. Passaram 25 percursos em frente ao Centro de Dewford e 25 pela praça livre. O deslocamento observado foi de quatro pixels junto ao beiral e zero na praça e após a saída da borda. Os quatro controles mantiveram as amostras originais de caminhada e saudação. A comparação usou seis percursos na versão anterior. Sete regressões de Surf e três de gestos também passaram. A verificação visual foi local em Dewford. A regra não identifica todos os tipos de telhado do jogo.

~~~sh
git show 1b5113e7:games/super-fire-red/src/party_follower.c > /tmp/roof-pre.c
python3 games/super-fire-red/scripts/test_follower_flight.py "$BUILD" /tmp/roof-before --quick --baseline /tmp/roof-pre.c
python3 games/super-fire-red/scripts/test_follower_flight.py "$BUILD" /tmp/roof-after --reference /tmp/roof-before/emulator.log
python3 games/super-fire-red/scripts/test_follower_flight.py "$BUILD" /tmp/roof-clear --plaza
~~~

## Trote e alongamento dos quadrúpedes

Onze espécies, entre elas Growlithe, Houndour e Absol, recuam com dois impulsos curtos. Outras dez, incluindo Eevee e suas cinco evoluções destas gerações, têm um alongamento mais demorado. Os dois gestos usam as poses do ícone sem trocar sua orientação e recuam até três pixels. O movimento ao retomar a caminhada descarta o deslocamento da pausa.

Em Dewford, a opção --paws cobre 21 espécies e um controle com Rattata. Há 24 testes de Surf contando as interrupções de Absol e Delcatty. A combinação --paws --portraits --turn cobre as 21 espécies e o controle chegando pela direita. O jogador interrompe a animação após 55 amostras, e o teste mede o alinhamento do acompanhante durante a curva. Os passos 38 e 54 mostram o alongamento e o trote. O passo 80 mostra a caminhada retomada.

~~~sh
git show aa775f03:games/super-fire-red/src/party_follower.c > /tmp/paws-pre.c
python3 games/super-fire-red/scripts/test_starter_motion.py "$BUILD" /tmp/paws-before --paws --quick --portraits --baseline /tmp/paws-pre.c
python3 games/super-fire-red/scripts/test_starter_motion.py "$BUILD" /tmp/paws-after --paws --quick --portraits
python3 games/super-fire-red/scripts/test_starter_motion.py "$BUILD" /tmp/paws-turn --paws --portraits --turn
python3 games/super-fire-red/scripts/test_starter_motion.py "$BUILD" /tmp/paws-surf --paws
~~~

## Retorno à rua depois dos interiores

Em uma cópia descartável compilada, execute
`python3 games/super-fire-red/scripts/test_follower_interiors.py "$BUILD"`.
Deixe DEWFORD_ACTIVE sem definir. O teste no mGBA inicia cada caso na rua e usa
o direcional e A para circular pelas portas, escadas e elevador.

- Pikachu sobe até a cobertura da loja de Lilycove e pega o elevador do 5F ao 1F (72 posições).
- Eevee entra e sai duas vezes da casa do Sr. Pokémon na Rota 30 (53 posições).
- Taillow sobe ao 2F do Cove Lily Motel e retorna à rua (38 posições).

As 163 verificações com o jogador parado cobrem a presença de um único sprite
e sua paleta na rua, a liberação de ambos nos interiores e o retorno visível
a um bloco do jogador após o primeiro passo. Há uma verificação extra com o
menu do elevador aberto. As capturas e o log ficam em $BUILD/follower-interiors.
O teste não examina cada quadro dos fades nem valida o restante da campanha.

## Gesto de amizade com A

Na rua, vire para o acompanhante e espere o salto de saudação terminar.
Aperte A para receber outro salto. A partir de 220 de amizade, ele dá dois
saltos curtos seguidos. O limite acompanha a evolução por amizade do jogo.
O gesto não aumenta a amizade, não abre diálogo e não captura o comando A.
Andar ou olhar para outro lado encerra o gesto. Segurar A não o repete.
A consulta de amizade acontece apenas ao iniciar uma resposta. A animação
reaproveita o sprite e o espaço de estado existentes.

Em uma cópia descartável, rode com DEWFORD_ACTIVE sem definir:

~~~sh
python3 games/super-fire-red/scripts/test_follower_affection.py "$BUILD" /tmp/after
~~~

Para medir a diferença, repita com outra pasta de saída e a opção
--baseline /tmp/before.c apontando para a versão anterior de party_follower.c.
O teste no mGBA compara as alturas quadro a quadro para Rattata (0, 219, 220
e 255 com interrupção), Pikachu (255) e Taillow (70 e 255). São 374 quadros
por versão. Os casos completos gravam os saltos em step20 e step21.

## Saltos e movimentos rasteiros em terra

Quando o personagem para, Spoink e outras 11 espécies fazem um salto de
até quatro pixels e voltam com um segundo salto menor. Ekans e outras
oito espécies fazem duas ondulações baixas. Se o treinador estiver
diretamente a leste ou oeste, as duas ondulações se afastam dele.
A posição lógica e as colisões ficam intactas. O movimento reutiliza
as duas poses do ícone e termina ao caminhar, interagir ou usar Surf.

Em uma cópia descartável, com DEWFORD_ACTIVE desativado, rode

~~~sh
cd games/super-fire-red/scripts
python3 -B test_starter_motion.py "$BUILD" /tmp/ground --ground
python3 -B test_starter_motion.py "$BUILD" /tmp/bend --ground --portraits --turn
python3 -B test_starter_motion.py "$BUILD" /tmp/east --ground --portraits --horizontal --quick
~~~

Para comparar os quadros, use `--ground --portraits --quick` com e sem
`--baseline /tmp/antes.c` em pastas de saída diferentes. No mGBA,
as duas compilações instrumentadas da praça usaram 261.252 bytes de
EWRAM e 29.824 bytes de IWRAM. A animação acrescentou 268 bytes de ROM.
Os valores se referem ao teste isolado, antes de outras alterações de memória.

## Curvas com salto

Pikachu, Chansey, Kangaskhan e Doduo iniciam a virada a seis pixels do destino em curvas de 90 graus. O salto acrescenta até dois pixels de altura visual. A posição de colisão continua seguindo o trajeto original. O teste `test_follower_corner.py --bank` verificou 16 amostras por espécie no mGBA e usou Pidgey como controle. A cobertura segue em 27 espécies com folhas direcionais e 359 com ícones.

## Deslizamento nas curvas

Lapras, Kabuto, Omanyte e Voltorb viram a oito pixels do destino e sobem um pixel ao deslizar pela curva. O mGBA verificou 16 amostras de movimento por espécie, com Pikachu como controle. A mudança usa as folhas direcionais existentes.

## Bote nas curvas

Meowth, Nidoran♀, Nidoran♂ e Nidorino começam a virar a nove pixels do destino e ganham até dois pixels de altura. Foram verificadas 16 amostras por espécie e Pikachu serviu de controle. As 27 folhas direcionais já existentes foram mantidas.

## Passos alternados nas curvas

Psyduck, Slowpoke, Slowbro e Seel viram a oito pixels do destino e fazem dois movimentos de um pixel com apoio no meio da curva. A trajetória permanece igual. O mGBA verificou 16 amostras por espécie, com Meowth como controle. A cobertura segue em 27 folhas direcionais.

## Curvas das últimas sete folhas disponíveis

Clefairy, Jigglypuff e Wigglytuff flutuam ao virar a dez pixels do destino. Machop, Machoke, Poliwrath e Cubone apoiam o pé e tomam impulso aos oito pixels. O teste no mGBA registrou 160 amostras entre sete espécies, duas referências anteriores e Psyduck como controle. As 27 espécies com folhas direcionais agora têm perfis de curva em sete grupos. As demais 359 usam ícones.

## Etapa 78 — Insetos

Caterpie, Metapod, Butterfree, Weedle, Kakuna, Beedrill, Wurmple, Silcoon, Beautifly, Cascoon e Dustox elevam a cobertura a 110/386 (28,5%). Restam 276. Laterais espelhadas, sem passadas independentes. O banco bugs passou no mGBA antes e depois. scripts/gallery_campaign78.py incorpora as 176 capturas de comparação e seis da campanha a partir dos arquivos locais.

## Etapa 79 — Ledyba e Ledian

112/386 espécies (29,0%) com poses direcionais. Restam 274. Banco ladybugs no mGBA com poses laterais espelhadas. Os 16 pares de capturas diferem. O script scripts/gallery_campaign79.py usa arquivos locais e inclui também a comparação do editor de EVs, a campanha e o boletim em cenários separados.

## Etapa 80 — Spinarak e Ariados

114/386 espécies (29,5%) com poses direcionais e 272 restantes. O banco spiders passou antes e depois no mGBA, com 16 amostras de movimento por espécie. As 16 comparações de PNG mostram diferenças. As laterais usam espelhamento. O gerador scripts/gallery_campaign80.py incorpora os pares disponíveis em output/f80pre e output/f80post.

## Etapa 81 — Venonat e Venomoth

116/386 espécies (30,1%) com poses direcionais e 270 restantes. O banco moths usa TWIRL no solo e GLIDE em voo, com laterais espelhadas. As 16 comparações de imagem mudaram. O gerador da galeria agrupa as etapas 80 e 81.

## Etapa 82 — Paras e Parasect

118 de 386 espécies com poses direcionais (30,6%). Os testes do banco mushrooms no mGBA confirmaram o movimento de solo TWIRL antes e depois. As 16 comparações mostram mudanças. O movimento usa três poses com espelhamento lateral.

## Etapa 83 — Surskit e Masquerain

120/386 espécies com poses direcionais (31,1%). Restam 266. O banco skaters usa TWIRL para Surskit e GLIDE para Masquerain, com laterais espelhadas. As 16 comparações de captura mudaram entre as duas versões. Na Devon 2F, o puzzle também aceita companheiros com ícone. A interação foi testada com Blastoise e Ditto.

## Etapa 85 · Curva das aves para o norte

Na saída de uma curva horizontal para o norte, o movimento de Pidgey, Pidgeotto, Pidgeot, Spearow e Fearow agora abre espaço para a mochila. A ave sobe de camada durante a curva para que a borda do telhado não oculte suas asas. A posição lógica da trilha permanece igual. A mudança não altera o ponto de parada nem a direção dos quadros.

Para reproduzir, rode `test_follower_corner.py` com `--bank field-birds` nas duas versões, em cópias descartáveis. Para a referência 4c7a18fe, adicione apenas o grupo `'field-birds': BIRDS` a BANKS no teste antigo. Salve as saídas em `output/field85pre` e `output/field85post` e execute `python scripts/gallery_campaign85.py`. As capturas usam a aproximação pela esquerda. A aproximação pela direita ainda precisa de validação visual.

## Etapa 86 · Conversa e formatos de folha

Fique de frente para o acompanhante visível, segure B e aperte A. As reações verificam primeiro os PS e as condições de saúde, depois a oficina da Devon, Olivine, a amizade e o tipo de mapa. A conversa não altera amizade, inventário nem progresso. A interação comum com o mapa tem prioridade.

O projeto usa uma implementação própria. O [Merrp](https://github.com/PokemonSanFran/merrp/tree/followers-expanded-id) serviu de referência de comportamento. Não foram importados textos, sprites ou scripts desse repositório.

Cada espécie registrada deve fornecer três poses na ordem sul, norte e oeste. O jogo espelha o perfil para leste. Cada quadro ocupa 128 ou 512 bytes em 4bpp, conforme a resolução. A arte maior deve estar alinhada pela base. O motor preserva a posição lógica do acompanhante e usa a mesma reserva de memória gráfica.

Execute `python scripts/check_partner_sheet.py folha.png` para verificar arquivos PNG locais. A ferramenta testa transparência, grade, quadros repetidos e paleta de até 15 cores visíveis em RGB555. A validação não instala os gráficos e não determina se a direção de cada pose está correta.
