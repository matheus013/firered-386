#!/usr/bin/env bash
# Cross-compile in a private copy. Usage: bash windows/build.sh SDK_PREFIX OUTPUT_DIR
set -euo pipefail
modern=$(cd "$(dirname "$0")/.." && pwd)
sdk=$(realpath "${1:?Pass an x86_64-w64-mingw32 prefix with SDL2, zlib and libpng}")
dest=$(realpath -m "${2:?Pass a destination directory}")
work=$(mktemp -d -t vba-win.XXXXXXXX)
echo "Windows build in $work"
mkdir -p "$work/vba-link" "$work/modern" "$dest"
cp -a "$modern/../vba-link/src" "$work/vba-link/"
cp "$modern/../vba-link/win32/dependencies/zlib/zutil.h" "$work/modern/"
cp "$modern"/{Makefile,adapt_sdl.py,video.cpp,video.h} "$work/modern/"
python3 "$modern/windows/adapt_link.py" "$work/vba-link/src"
cd "$work/modern"
make -k -j6 CXX=x86_64-w64-mingw32-g++ CC=x86_64-w64-mingw32-gcc \
    CPPFLAGS="-DSDL -DC_CORE -DBKPT_SUPPORT -DSYSCONFDIR=\\\".\\\" -I. -I../vba-link/src/sdl -I$sdk/include/SDL2 -I$sdk/include -D_WIN32_WINNT=0x0601 -DNOMINMAX -DWIN32_LEAN_AND_MEAN" \
    LDFLAGS="-L$sdk/lib -static-libgcc -static-libstdc++" \
    LDLIBS="-lmingw32 -lSDL2main -lSDL2.dll -lpng16 -lz -lws2_32 -lwinpthread -limm32 -lversion -lsetupapi -lwinmm"
cp build/vba-modern.exe "$dest/"
cp "$sdk/bin/SDL2.dll" "$dest/"
cp "$(x86_64-w64-mingw32-g++ -print-file-name=libwinpthread-1.dll)" "$dest/"
x86_64-w64-mingw32-objdump -p "$dest/vba-modern.exe" | grep 'DLL Name:'
