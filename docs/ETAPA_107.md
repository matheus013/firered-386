# Etapa 107 · Catálogo e encontros

## Tradução e interface

Das 6.191 pendências da etapa 106, a revisão alterou 6.014 textos, manteve 38 originais e deixou 139 categorias a cargo da tabela por espécie. O catálogo atual reúne 12.246 chaves. São 10.761 substituições revisadas e 1.485 entradas classificadas sem troca global. O relatório em `hack-data/localization/coverage.json` separa os motivos.

Em `games/super-fire-red`, execute `python scripts/generate_locale.py --check` e `python scripts/test_localization.py`. A verificação da ROM conferiu as 10.761 entradas compiladas. O gerador verifica marcadores, controles e chaves. O indicador de revisão linguística integral continua falso até conferir os contextos de uso. A [revisão de interface](UI_UX_107.md) alimenta a [issue 70](https://github.com/matheus013/pokemon-g-world/issues/70).

## Encontros e persistência

A mensagem ao tentar capturar os guardas da horda espera A ou B. Nos dois guardas, a mochila voltou com as mesmas cinco bolas. O teste de recuperação no mGBA cobre cinco cenários em cada idioma, incluindo derrotas, capturas frustradas e o encontro comum seguinte. Também corrigimos leituras de argumentos nulos em animações de combate e o caminho de cálculo da Master Ball.

| Teste | Escopo por sistema nativo |
|---|---|
| test_native.py | Seis verificações de inicialização, modos, importação e persistência na build de produção |
| test_native_encounters.py | Por idioma, seis cenários de Alpha e horda, cinco de recuperação e um de Safari em Fuchsia com pagamento, captura e saída |
| test_native_dex.py | Registro na Pokédex em português e inglês. As duas capturas comparadas em 1280×720 coincidiram pixel a pixel entre Windows e Linux |

Os testes de encontro usam executáveis instrumentados com ações programadas. Em cada idioma, sete capturas são reabertas em processos novos para conferir mapa, equipe, identificação, HP e marcador Alpha. A matriz cobre casos pontuais. Faltam campanha contínua, todas as áreas Safari no PC e inspeção visual de cada diálogo.

## Evidência local

ROM GBA SHA-256 `4eba0b3a67b76f2725dc0902e86e65108c05622b5baa7cabc7767907bd628c92`. O script `scripts/gallery_campaign107.py` monta dez comparações em `output/galeria107.html` usando as capturas locais das pastas de teste. ROM, saves e capturas ficam fora do Git.

No Windows em PT-BR, a primeira sessão de Safari esgotou as bolas sem captura. A verificação de equipe falhou. A repetição passou com duas criaturas na equipe após reabrir o save. A validação agora rejeita a vaga vazia antes de anunciar sucesso na recarga. A captura continua aleatória e pode exigir outra sessão.
