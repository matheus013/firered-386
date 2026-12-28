# Saída ampliada no VBA Link para Windows

A alteração está no código do frontend Win32 legado do fork VBA Link 1.8 LAN/WiFi.
Ela ainda exige compilação e teste da interface Windows. Não atualiza o executável
instalado, o frontend SDL, o protocolo de rede, as ROMs ou os saves.

## Como usar na versão compilada

1. Em **Options → Video → Render Method**, escolha **OpenGL**.
2. Em **GL Output**, escolha 1280 × 720, 1920 × 1080, 2560 × 1440 ou 3840 × 2160.
   O menu desabilita tamanhos maiores que a área de trabalho principal.
3. Escolha **GL Bilinear** para suavização, **GL Nearest** para pixels definidos
   ou **GL Integer (pixel perfect)** para múltiplos inteiros. Para preservar a proporção
   nos dois primeiros modos, desative **Fullscreen stretch to fit**. O modo inteiro
   sempre preserva a proporção. O limite existente de escala continua valendo.
4. Use x1–x4 para voltar à janela clássica. O menu **Other Full Screen** continua
   disponível para a área de trabalho inteira.

A seleção usa a janela sem bordas do VBA e centraliza a saída na tela principal.
Em um monitor maior que o perfil escolhido, a janela ocupa só parte da tela.
O modo do monitor permanece inalterado. A resolução e o filtro usam as preferências
existentes do emulador. O driver OpenGL determina se a renderização usa hardware.
O programa não escolhe uma placa específica. Não há geração de detalhes novos.

| Saída | GBA com escala inteira | GBA proporcional com suavização |
|---|---|---|
| 1280 × 720 | 960 × 640 | 1080 × 720 |
| 1920 × 1080 | 1440 × 960 | 1620 × 1080 |
| 2560 × 1440 | 2160 × 1440 | 2160 × 1440 |
| 3840 × 2160 | 3120 × 2080 | 3240 × 2160 |

Os valores pressupõem escala máxima ilimitada. As margens evitam cortar ou esticar a imagem.

## Compilação e evidência

O projeto legado `emulator/vba-link/win32/vba_vs2005.sln` usa MFC estático Win32,
OpenGL32 e bibliotecas antigas do SDK DirectX, incluindo D3DX9 e DxErr. É preciso
abrir o projeto com ferramentas compatíveis ou migrar o formato VCProj e usar
a configuração Win32 com MFC. O ambiente usado aqui tem Build Tools 18 sem
`afxwin.h`. A compilação completa, a aceleração no driver, o controle de tela
cheia e as capturas comparativas de uma partida ficam pendentes.

A geometria compartilhada pelo renderizador e pelo teste passou em Windows x86
com MSVC e em Linux com GCC no modo C++98. Na raiz do projeto, em um prompt
de desenvolvimento x86, execute

```bat
cl /nologo /W4 /WX /EHsc emulator\tests\test_gpu_output.cpp /Fe:%TEMP%\vba-geometry-test.exe /Fo:%TEMP%\vba-geometry-test.obj
%TEMP%\vba-geometry-test.exe
```

Em Linux, execute

```sh
g++ -std=c++98 -Wall -Wextra -pedantic -Werror emulator/tests/test_gpu_output.cpp -o /tmp/gpu-tests
/tmp/gpu-tests
```

A validação cobre GBA, GB e GB com borda, perfis incompatíveis, saída vertical,
limite de escala e janela menor que o quadro original. Não exercita MFC ou o driver.
