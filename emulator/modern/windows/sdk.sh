#!/usr/bin/env bash
# Debian 12 with deb-src enabled and apt indexes refreshed.
# Install g++-mingw-w64-x86-64-posix curl ca-certificates dpkg-dev make python3.
set -euo pipefail
prefix=$(realpath -m "${1:?Pass destination prefix for the Windows SDK}")
work=$(mktemp -d -t vba-sdk.XXXXXXXX)
mkdir -p "$prefix"
cd "$work"
curl -fLsS --retry 2 https://github.com/libsdl-org/SDL/releases/download/release-2.30.11/SDL2-devel-2.30.11-mingw.tar.gz -o sdl.tar.gz
echo '0590db0a47b564aab92499ed03eaa75db9aee17c371080caa3b05df9d49d9ff9  sdl.tar.gz' | sha256sum -c -
tar -xzf sdl.tar.gz
cp -a SDL2-2.30.11/x86_64-w64-mingw32/. "$prefix/"
apt-get source zlib libpng1.6
cd zlib-*/
x86_64-w64-mingw32-gcc -O2 -c adler32.c compress.c crc32.c deflate.c gzclose.c gzlib.c gzread.c gzwrite.c infback.c inffast.c inflate.c inftrees.c trees.c uncompr.c zutil.c
x86_64-w64-mingw32-ar rcs "$prefix/lib/libz.a" *.o
cp zlib.h zconf.h "$prefix/include/"
cd "$work"/libpng1.6-*/
CPPFLAGS="-I$prefix/include" LDFLAGS="-L$prefix/lib" ./configure --host=x86_64-w64-mingw32 --prefix="$prefix" --disable-shared --enable-static
make -j4 install
