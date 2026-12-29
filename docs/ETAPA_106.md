# Etapa 106 · Auditoria de interface, idioma e encontros

| Verificação | Resultado |
|---|---|
| [Pokédex e localização](PT_106.md) | 386 descrições revisadas, 273 categorias distintas. Na tela de registro, altura em m e peso em kg no PT-BR. O inglês mantém as medidas originais. |
| Interface | 4.814 campos medidos sem falhas. Categorias dos golpes em EN e PT-BR. Quatro registros por idioma no mGBA antes e depois. |
| [Safari](SAFARI_106.md) | 24/24 saídas em cenários preparados. Em Kanto, pagamento, captura e retorno ao campo em EN e PT-BR. |
| [Alphas, hordas e raids](ALPHA_106.md) | Seis casos de batalha e seis fugas regionais no mGBA. Verificação de contratos, bloqueio de captura dos guardas e restauração de HP. |
| PC | Windows e Linux compilaram 309 unidades C e 361 de dados. Seis testes por sistema, incluindo importação e regravação de save. |
| GBA | SHA-256 `7ba8ab0f4e0c02295d8df171190aa5d81e10b297840a70f3280f0c100137f6bf` |

Safari e encontros foram exercitados em cópias instrumentadas da base da etapa 105. Na build final foram repetidos o teste de captura de Kanto em PT-BR, seis cenários de combate com guardas e raids e seis fugas de contratos, além dos testes da interface e das builds nativas. O roteiro completo continua reservado para a fase de balanceamento.

Os testes deixam abertas a [paridade das batalhas e do Safari no PC](https://github.com/matheus013/pokemon-g-world/issues/68) e a [revisão linguística e visual](https://github.com/matheus013/pokemon-g-world/issues/69). Os percentuais dos módulos continuam como estimativas até a validação desses itens.

## Comparação local

Execute `python games/super-fire-red/scripts/gallery_campaign106.py output` na raiz com as capturas em `output/compare106` e `output/safari106`. O gerador verifica os oito pares da Pokédex antes de gravar a página. A sequência do Safari documenta uma partida de teste. As imagens e os executáveis ficam fora do repositório.
