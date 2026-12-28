# Compras nos Poké Marts do leste de Hoenn

| Cidade | Modo | Saldo inicial | Ultra Balls compradas | Saldo após compra | Saída pelo sul |
|---|---|---:|---:|---:|---|
| Mossdeep | Normal | 10.000 | 1 | 8.800 | (37, 19) |
| Sootopolis | Normal | 10.000 | 1 | 8.800 | (17, 30) |
| Mossdeep | Hardcore | 10.000 | 1 | 8.800 | (37, 19) |
| Sootopolis | Hardcore | 10.000 | 1 | 8.800 | (17, 30) |

Quatro execuções independentes no mGBA passaram. Cada execução prepara um
save novo na rua com modo, dinheiro e equipe definidos. Os comandos do
direcional e os botões A e B conduzem o jogador pela porta, até o balcão e
de volta à rua. O teste usa o script real do vendedor. Após a compra,
confere o preço do primeiro item, a quantidade da Ultra Ball na mochila,
a integridade do heap e a devolução dos controles antes de sair da loja.

## Reprodução

Utilize uma cópia descartável compilada do jogo. A instrumentação substitui
arquivos de código nessa cópia e requer libmgba, libpng e a ferramenta de
compilação GBA. Mantenha a variável DEWFORD_ACTIVE desativada.

    python3 -B games/super-fire-red/scripts/test_hoenn_mart_purchase.py /tmp/estore25

A pasta mart da cópia contém o registro emulator.log e as capturas.
A ordem dos casos segue a tabela. Os quadros 20, 21, 22 e 10 mostram,
respectivamente, a lista, a confirmação, o controle no balcão e a saída.
A cobertura se limita à primeira mercadoria e ao fechamento com B. Venda,
bolsa cheia, dinheiro insuficiente e o comando SEE YA não foram testados.
