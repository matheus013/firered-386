# Mods no VBA Link Modern

Abra `launcher.pyw` com Python 3.10+ e Tkinter. Selecione o executável do
fork, a ROM base e os patches IPS ou BPS. Use Subir e Descer para escolher
a ordem. O resultado de cada patch é a entrada do seguinte. A última alteração
prevalece se dois IPS escreverem no mesmo endereço. Os perfis JSON guardam
caminhos locais, filtro e resolução, sem incluir a ROM ou escolher executáveis.

O lançador usa Flash de 128 KiB para FireRed. Cada combinação de ROM base,
nome de perfil e sequência de patches tem uma pasta em `~/.vba-modern`.
Mudar qualquer um desses elementos cria uma campanha separada. Volte à
combinação anterior para continuar o save. Não execute o mesmo perfil duas
vezes simultaneamente. A cópia temporária .gba é removida ao encerrar o
emulador. Após uma interrupção forçada, confira se o jogo fechou antes de
remover uma cópia temporária remanescente. Preserve os arquivos .sav e .sgm.

Para verificar sem abrir o jogo e depois iniciar pelo terminal:

```sh
python mods.py base.gba traducao.bps ajustes.ips --profile campanha --check
python mods.py base.gba traducao.bps ajustes.ips --profile campanha --emulator ./build/vba-modern
```

O BPS valida a origem, o patch e o resultado por CRC32. O IPS não declara a
versão esperada. Use `--sha256 HASH_DA_BASE` para verificar a base nessa
situação. A opção `--flash 64` atende jogos com Flash de 64 KiB. O tamanho
máximo da ROM final é 32 MiB. A aplicação de patches é feita antes da
inicialização. Não há execução de scripts de terceiros nem recarga durante a
partida. O comando `python -m unittest test_mods` testa os formatos e perfis.
