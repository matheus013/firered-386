# Johto · As duas luzes de Olivine

No S.S. Aqua, uma segunda luz ameaça confundir a frota que segue o farol de AMPHAROS. A missão opcional usa os mapas da expansão e personagens dos recursos locais. A rota de barco para Lilycove continua independente.

## Percurso e persistência

Depois de curar AMPHAROS no farol, entre no porto de Olivine pela porta em (31,15) e fale com a mulher junto ao balcão. A viagem do navio não inicia um embarque obrigatório. É possível recusar o pedido ou voltar aos locais já visitados.

| Estado | O que fazer | Próximo estado |
|---|---|---|
| 0 | Com AMPHAROS curado, aceite o pedido no porto. | 1 |
| 1 | No 1F, fale com o marujo da primeira cabine à esquerda. | 2 |
| 2 | Suba a escada oeste e visite a segunda cabine da direita no 2F. O passageiro cobre o espelho. | 3 |
| 3 | Na escada leste do 2F, encontre o capitão e confirme que a segunda luz era um reflexo. Uma resposta errada permite nova tentativa. | 4 |
| 4 | Volte à responsável no porto e receba uma BIG PEARL. Se não couber, libere espaço e repita a conversa. | 5 |
| 5 | O relato da volta dos barcos fica disponível no porto. Não há outro prêmio. | 5 |

O estado usa VAR_0x40CB, livre na auditoria do código anterior. O farol é apenas consultado em VAR_0x40F8. O script não consome os marcadores das missões de rádio, da luz do farol ou do ferry. Há diálogos nas demais cabines, na cozinha e no convés. Olhe para as escotilhas na parede norte dos corredores e aperte A para ver indicações do andar e a próxima pista.

## Testes pontuais

O teste em games/super-fire-red/scripts/test_aqua_signal.py recebe uma cópia descartável da compilação GBA. O argumento --ptbr ativa os diálogos em português e --before captura quatro posições na versão anterior.

O mGBA recebeu posições e estados iniciais preparados por cenário. No caso 5, o teste salva após receber a pérola. No caso 6, reinicia e lê a memória flash para verificar o estado 5, a quantidade da pérola e a ausência de uma segunda entrega. O caso 17 prepara uma pilha de 999 pérolas para rejeitar a entrega. A verificação não é uma partida contínua desde Pallet nem uma validação de save entre versões.

### Resultado no mGBA

- 43 cenários em test_aqua_signal.py. Os primeiros 19 cobrem a missão, a recusa, a resposta incorreta, a consulta fora de ordem, a pilha cheia, o bloqueio antes do farol e a recarga após o prêmio. Os outros 24 comparam as seis pistas de cada um dos quatro corredores. Há 20 escotilhas interativas. O teste escolhe uma por andar.
- test_aqua_walk.py percorreu a missão inteira em 204 comandos, incluindo as cinco conversas em português. O teste prepara a posição no porto e o farol curado. Dali em diante, usa o píer, os corredores, as portas e as escadas no mesmo jogo até voltar à atendente e receber uma BIG PEARL. Os cinco avanços do marcador e a quantidade da recompensa foram conferidos.
- As quatro comparações de imagem da versão anterior abrangem a atendente, o marujo da cabine, o passageiro e o capitão. As salas dos demais passageiros receberam diálogos locais. O teste de percurso não aciona todas as falas opcionais.
