# Etapa 104 · Movimento, formas e vídeo

## Como usar

No PC, pressione **F6** para alternar entre a imagem original, 2× e 4×. A troca vale para a sessão e ignora repetição automática de tecla. A variável de ambiente `FIRERED_HD` aceita 0, 2 e 4. O valor legado 1 continua escolhendo 2×. O filtro é calculado na CPU. O SDL faz a composição e o redimensionamento final.

A versão GBA mantém a resolução do console. Ambas as versões compartilham os ajustes de movimento e de clima com o [pacote local Merrp](MERRP.md). Os registros 440 a 442 guardam as folhas de Castform sob sol, chuva e neve. Os 440 registros anteriores permaneceram idênticos. Os índices adicionais são exclusivos do desenho em campo. O pacote anterior também compilou.

## Cobertura da bateria de testes

| Verificação | Resultado |
|---|---|
| Folhas e paletas | 416 folhas, 2.496 quadros, duas paletas por folha. Nenhum pixel opaco usou o magenta reservado |
| Movimento em C com imagens simuladas | 416 folhas × 4 direções, 256 amostras de repouso e 17 posições em cada uma de cinco superfícies |
| Curvas no mGBA | 386 espécies com oito imagens por espécie |
| Terreno no mGBA | Areia, grama, poça, água rasa, flutuação sobre grama e desnível. A sonda de ocupação distinguiu um objeto em outro nível de um no mesmo nível |
| Formas no mGBA | 28 Unown com personalidades reais e oito condições climáticas de Castform. A troca de folha durante o passo preservou a trilha |
| Clima do mapa | Dewford, Olivine, Cianwood, Lake of Rage, neve e cume do Mt. Silver. A condição veio do mapa |
| Interior e água | 163 verificações em três percursos. Dewford–Slateport e retorno com 506 entradas e 16 capturas. Pikachu em terra, Lapras no Surf |
| PC nativo | Seis testes por sistema em Windows e Linux. A troca por F6 passou na janela do executável Windows |
| Vídeo | [16 combinações SDL por software](ETAPA_103.md) e três modos na GPU física |

Os testes isolam posições iniciais em cópias descartáveis. A travessia marítima verifica movimento e troca de montaria com encontros desativados. A validação das três campanhas na mesma partida permanece no backlog.

## GPU

O teste `scripts/test_hd_gpu_win.c` do jogo confirmou o adaptador NVIDIA GeForce RTX 4070 Ti no Direct3D 11. Usou um alvo de 3840×2160 fora da tela, com monitor em 1920×1080. Foram 120 quadros por modo, repetindo a mesma captura de 240×160.

| Modo | Média por quadro com filtro, envio, desenho e leitura final amortizada | Limpeza e desenho na GPU |
|---|---:|---:|
| Original | 0,577 ms | 0,045 ms |
| 2× | 0,995 ms | 0,058 ms |
| 4× | 1,961 ms | 0,041 ms |

A medição exclui a lógica de campanha e a apresentação em monitor físico 4K. Não permite calcular FPS do jogo inteiro. Para reproduzir a galeria da GPU, use os comandos de compilação e execução de `games/super-fire-red/scripts/test_hd_gpu_win.ps1` com a DLL SDL2 da build Windows.

## Limites visuais

A cobertura de 100% no painel se limita aos casos acima. O conjunto fornecido tem uma folha de campo atual de Deoxys. Em 15 pares de poses a arte do passo é idêntica, mesmo quando o código movimenta a folha. As cores visíveis de Haunter e Castform sob chuva e neve são iguais nas duas paletas fornecidas. Os desenhos e cores originais foram preservados. O telhado de Dewford encobre parte do acompanhante ao passar atrás do Centro.

## Galeria local

O gerador `scripts/gallery_campaign104.py` reúne 48 cenas em `output/galeria104.html`. As pastas de entrada ficam em `output/compare104`. Use as capturas dos testes `test_partner_forms.py`, `test_partner_terrain.py` e `test_partner_weather.py` nas versões anterior e atual. A comparação da GPU fica em `output/gpu104/index.html`. ROMs, folhas, saves, capturas e executáveis ficam fora do Git.
