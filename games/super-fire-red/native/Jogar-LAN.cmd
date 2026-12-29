@echo off
setlocal
cd /d "%~dp0"
echo G World - LAN experimental para 2 PCs na mesma rede privada
echo Salve no mapa antes de conectar. Uma queda encerra a sessao.
echo No mapa, ambos usam a mesma tecla. O anfitriao deve apertar primeiro.
echo F8 Pokemon Jump - F9 Dodrio - F10 Berry Crush
echo Coloque o Pokemon elegivel em primeiro ou leve frutas e o porta-frutas.
choice /C HE /M "H para hospedar ou E para entrar"
if errorlevel 2 goto join
set "GW_LAN=host"
set "GW_LAN_PEER="
set /p "GW_LAN_PEER=IPv4 do convidado: "
if not defined GW_LAN_PEER exit /b 1
goto play
:join
set "GW_LAN="
set /p "GW_LAN=IPv4 do anfitriao: "
if not defined GW_LAN exit /b 1
:play
pokemon-g-world.exe
