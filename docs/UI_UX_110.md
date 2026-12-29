# Etapa 110 · Interface e velocidade

## Controles de velocidade no PC

Use Opções → Velocidade, ajuste com esquerda e direita e saia do menu para aplicar. A escolha vale para a sessão. O GBA mantém as oito linhas originais. O menu nativo tem nove linhas e ajusta a área de desenho para evitar que uma linha apague a base das letras da anterior.

| Comando | Resultado |
|---|---|
| 1 a 9 na fileira superior | Seleciona o múltiplo correspondente |
| 0 | Seleciona 10× |
| Segurar Espaço ou RT no Windows | Mantém 10× até soltar e restaura a escolha anterior |
| F1 | Abre os atalhos |
| F6 | Alterna o filtro de imagem, independente da velocidade |

O título da janela mostra a velocidade solicitada. O teste de 360 quadros no Windows registrou 6,025 s em 1×, 1,316 s em 5× e 0,694 s em 10×. A medição inclui custos de execução e encerramento. O resultado varia com a máquina, a cena e o filtro gráfico. Não houve avaliação auditiva de todos os níveis.

## Testes pontuais

| Área | Evidência | Limite |
|---|---|---|
| Controle Xbox 360 | A sessão do Windows registrou A durante a introdução e capturou as telas de confirmação, Randomizer e instruções. RT acionou 10× e ao soltar voltou a 1×. | Não percorreu todos os fluxos exclusivamente pelo controle. |
| Easy Chat | Nove instruções revisadas. Comparação do início da batalha entre versões. | Não cobre todas as combinações de palavras. |
| Guia de Fama | Título PT-BR renderizado na paleta original. O título EN foi comparado pixel a pixel. | Não percorre todas as fichas individuais. |
| Guia inicial | A sessão física mostrou corte nas instruções de Select e L/R. O texto encurtado foi conferido no Windows. | A primeira captura foi feita em transição. |
| Resgate marítimo | 412 passos em cada idioma com nome de sete caracteres. Travessia, Surf e recompensa. | Início preparado para a missão. |
| Transmissor | 2.194 passos em cada idioma. O percurso contorna a placa no segundo subsolo e recebe um Magnet. | Teste contínuo a partir de um estado preparado. |
| Lojas | O teste reconhece 69 catálogos e preserva os dados de acompanhantes da build. O balcão 0 de Celadon passou em português e inglês nos modos Normal e Hardcore. | Os demais balcões não foram repetidos nesta etapa. |
| Link | [Duas instâncias e limites](LINK_72.md). | Cabo e adaptador sem fio são protocolos distintos. |

As 40 imagens comparadas entre Windows e Linux coincidiram pixel a pixel, incluindo duas de Opções, os dois idiomas, o perfil reaberto e os dois filtros. As seis verificações de inicialização e save passaram nos dois sistemas. A troca de Wartortle por Butterfree foi confirmada por identificador e treinador original na memória flash das duas instâncias temporárias. O teste de cabo usou entrada preparada e não percorreu o atendimento no lobby.

As medições conferiram 4.814 campos. A verificação da ROM encontrou as 10.761 substituições compiladas e nenhuma pendência de catálogo. A [issue 72](https://github.com/matheus013/pokemon-g-world/issues/72) permanece aberta para cobertura em contexto e minijogos com conexão sem fio. Não se atribuiu 100% à interface ou ao idioma com base nesses testes.

## Reprodução

- Use scripts/test_native_speed.py --platform windows --prepare no ambiente de compilação e rode sem --prepare no Windows. Para Linux troque o argumento de plataforma. O teste abre Opções e percorre duas vezes para cima e uma para a esquerda. Confirma 10× ao sair em ambos os idiomas.
- scripts/test_help_chat_ui.py greeting fame abre as duas telas em cópia temporária da ROM. scripts/test_native_ui.py inclui as mesmas entradas e compara os filtros.
- scripts/test_rescue_journey.py e scripts/test_transmitter_journey.py aceitam uma cópia descartável de build, --language en ou ptbr e --long-name. Cada execução exige sua própria cópia.
- scripts/gallery_ui110.py recebe a pasta de capturas ui110 com os comparativos, as duas missões e as capturas de controles. As imagens de troca ficam em link72 na pasta superior. Imagens, saves e binários permanecem locais.

SHA-256 da ROM de referência das duas plataformas nativas

    79cd9b9563b1a209623159672fe29714fb5673e1bf08f69017bb93f74b6d016e
