# Etapa 103 · Acompanhantes, vídeo e Liga

## Acompanhantes

As folhas Merrp de 32×32 voltam a usar 30 perfis de repouso em 266 espécies. As outras 120 mantêm os ciclos direcionais existentes. A altura de voo é limitada nas olhadas laterais e perto dos pés do treinador. Os recursos locais e créditos seguem [Merrp](MERRP.md).

- `test_partner_cycles.py` exercita o código C com imagens simuladas. Passaram 386 espécies em quatro direções por 256 quadros, totalizando 395.264 amostras.
- `test_follower_corner.py --bank regional-pack` conferiu no mGBA as 386 espécies com oito capturas da curva por espécie. As 3.088 imagens passaram pela checagem de dimensões e cores.
- `test_partner_idle.py` comparou 80 amostras de cada versão em Rayquaza, Groudon, Kyogre, Magikarp, Magnemite e Ponyta. Na posição observada, a versão anterior usava a pose 2 e a nova alterna 2 e 3.

Faltam revisão visual de todas as combinações, formas alternativas e interação com terrenos. A cobertura de uma curva não garante que toda animação esteja correta.

## Vídeo no PC

Para ativar o filtro no PowerShell, a partir da raiz do projeto, execute os comandos abaixo.

```powershell
$env:FIRERED_HD = '4'
& './games/super-fire-red/output/pc/windows/pokemon-g-world.exe'
```

O valor `1` usa o filtro 2×. Remova a variável com `Remove-Item Env:FIRERED_HD` para voltar ao padrão. A opção 4× suaviza diagonais em 2× e duplica as amostras antes da interpolação linear do SDL. A resolução interna do jogo e a arte permanecem iguais. Janelas estreitas agora respeitam os dois limites da área disponível.

`test_pixel_hd.c` verifica pixels, diagonais e dimensões. `test_hd_output.c` testou efetivamente as duas bordas com SDL por software em 480×480, Full HD, 1440p e 4K, nas larguras 240 e 320 e escalas 2× e 4×. Passaram as 16 combinações. Desempenho em GPU e monitores físicos continuam sem medição.

## Ginásios e Liga

- `test_gym_records.py` verificou 24 ginásios, Indigo e revanche, a conclusão de Johto, os 13 requisitos de Hoenn e 48 falas distintas em inglês e PT-BR.
- `test_gym_revisits.py` passou em 21 casos por idioma, incluindo Jasmine antes e depois da cura de Ampharos e quatro estados da recepção de Ever Grande.
- `test_johto_leader_battles.py` e `test_hoenn_gym_battles.py` validaram 16 batalhas duplas e seus registros. A oitava vitória de Hoenn libera a orientação para a Liga. Revisitas oferecem pistas locais.
- Wallace reconhece a vitória no duelo. O livro oficializa o título. `test_hoenn_league_battles.py` venceu os cinco confrontos, registrou o título e retornou. A preparação agora inclui os oito ginásios na simulação com batalhas ativas.
- `test_league_finale.py` passou em 28 casos por idioma, incluindo comboio pendente, insígnias ausentes, registro e transmissão.

As batalhas usaram equipes reforçadas em cópias instrumentadas do jogo. A campanha contínua e o ajuste dos times continuam no backlog. Windows e Linux passaram nos seis testes nativos por plataforma, com 4× selecionado no Windows.

## Galeria local

`scripts/gallery_campaign103.py` lê as capturas de `output/compare103` e produz `output/galeria103.html`. As comparações de repouso e das revisitas ficam embutidas. A seção das 386 curvas usa a pasta vizinha `compare103/curves`. A comparação de vídeo em `hd103.html` usa o filtro C em uma captura de Dewford e simula a interpolação final no navegador. As galerias e os binários ficam fora do Git.
Em cada idioma, `test_hoenn_gym_battles.py --invites` também verificou Roxanne e Brawly como primeira e oitava vitórias. O convite apareceu somente na oitava, conforme o marcador temporário da cópia de teste.
