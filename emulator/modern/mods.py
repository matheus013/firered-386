"""Launch VBA Link Modern with an ordered stack of IPS/BPS data patches."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import zlib

MAX = 32 * 1024 * 1024


class Reader:
    def __init__(self, data):
        self.data, self.pos = data, 0

    def read(self, n):
        if n < 0 or self.pos + n > len(self.data):
            raise ValueError("Patch truncado")
        start = self.pos
        self.pos += n
        return self.data[start:self.pos]

    def number(self):
        value, shift = 0, 1
        for _ in range(6):
            byte = self.read(1)[0]
            value += (byte & 127) * shift
            if byte & 128:
                return value
            shift <<= 7
            value += shift
        raise ValueError("Inteiro BPS invÃƒÂ¡lido")


def ips(source, patch):
    r = Reader(patch)
    if r.read(5) != b'PATCH':
        raise ValueError("CabeÃƒÂ§alho IPS invÃƒÂ¡lido")
    out = bytearray(source)
    while True:
        offset = r.read(3)
        if offset == b'EOF':
            break
        offset = int.from_bytes(offset, 'big')
        size = int.from_bytes(r.read(2), 'big')
        if size:
            data = r.read(size)
        else:
            count = int.from_bytes(r.read(2), 'big')
            if not count:
                raise ValueError("RepetiÃƒÂ§ÃƒÂ£o IPS vazia")
            data = r.read(1) * count
        if offset > len(out):
            out.extend(bytes(offset - len(out)))
        out[offset:offset + len(data)] = data
    remaining = len(patch) - r.pos
    if remaining == 3:
        size = int.from_bytes(r.read(3), 'big')
        del out[size:]
        out.extend(bytes(size - len(out)))
    elif remaining:
        raise ValueError("Dados extras apÃƒÂ³s EOF do IPS")
    return bytes(out)


def bps(source, patch):
    if len(patch) < 19 or patch[:4] != b'BPS1':
        raise ValueError("CabeÃƒÂ§alho BPS invÃƒÂ¡lido")
    src_crc, dst_crc, patch_crc = struct.unpack('<III', patch[-12:])
    if zlib.crc32(patch[:-4]) != patch_crc:
        raise ValueError("CRC do patch BPS invÃƒÂ¡lido")
    r = Reader(patch[4:-12])
    if r.number() != len(source) or zlib.crc32(source) != src_crc:
        raise ValueError("ROM incompatÃƒÂ­vel com o BPS ou ordem incorreta")
    size = r.number()
    if not 0 < size <= MAX:
        raise ValueError("Tamanho de destino invÃƒÂ¡lido")
    r.read(r.number())
    out = bytearray()
    relative = [0, 0]
    while len(out) < size:
        command = r.number()
        kind, n = command & 3, (command >> 2) + 1
        if len(out) + n > size:
            raise ValueError("Escrita BPS fora do destino")
        if kind == 0:
            if len(out) + n > len(source):
                raise ValueError("Leitura BPS fora da origem")
            out.extend(source[len(out):len(out) + n])
        elif kind == 1:
            out.extend(r.read(n))
        else:
            delta = r.number()
            pos = relative[kind - 2] + (delta >> 1) * (-1 if delta & 1 else 1)
            data = source if kind == 2 else out
            if pos < 0 or pos >= len(data) or (kind == 2 and pos + n > len(source)):
                raise ValueError("CÃƒÂ³pia BPS invÃƒÂ¡lida")
            # TargetCopy may overlap the output currently being written.
            chunk = data[pos:pos + n]
            out.extend((chunk * ((n + len(chunk) - 1) // len(chunk)))[:n])
            relative[kind - 2] = pos + n
    if r.pos != len(r.data) or zlib.crc32(out) != dst_crc:
        raise ValueError("Resultado BPS invÃƒÂ¡lido")
    return bytes(out)


def load(path, limit):
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError(f"Tamanho invÃƒÂ¡lido em {path.name}")
    return data


def prepare(rom, patches, profile, expected=None):
    if rom.suffix.lower() != '.gba':
        raise ValueError("Selecione uma ROM .gba")
    data = load(rom, MAX)
    base = hashlib.sha256(data).hexdigest()
    if expected and base != expected.lower():
        raise ValueError("SHA-256 da ROM base nÃƒÂ£o confere")
    identity = hashlib.sha256((base + ':' + profile).encode())
    for path in patches:
        apply = {'.ips': ips, '.bps': bps}.get(path.suffix.lower())
        if not apply:
            raise ValueError(f"Formato nÃƒÂ£o suportado: {path.name}")
        patch = load(path, MAX * 2)
        data = apply(data, patch)
        identity.update(hashlib.sha256(patch).digest())
    if not 192 <= len(data) <= MAX:
        raise ValueError("Tamanho final incompatÃƒÂ­vel com GBA")
    return data, 'mod-' + identity.hexdigest()[:24]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    parser.add_argument('patches', type=Path, nargs='*')
    parser.add_argument('--profile', default='default')
    parser.add_argument('--sha256', help='SHA-256 esperado da ROM sem mods')
    parser.add_argument('--flash', choices=['64','128'], default='128')
    parser.add_argument('--emulator', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data, name = prepare(args.rom, args.patches, args.profile, args.sha256)
    print(json.dumps(dict(profile=args.profile, save=name, bytes=len(data),
                          sha256=hashlib.sha256(data).hexdigest())), flush=True)
    if args.check:
        return 0
    exe = args.emulator or Path(__file__).parent / 'build' / ('vba-modern.exe' if os.name == 'nt' else 'vba-modern')
    exe = exe.resolve(strict=True)
    root = Path.home() / '.vba-modern' / name
    root.mkdir(parents=True, exist_ok=True)
    game = root / (name + '.gba')
    # Exclusive creation prevents two sessions from sharing the same save.
    with game.open('xb') as stream:
        stream.write(data)
    try:
        env = dict(os.environ, HOME=str(root), USERPROFILE=str(root))
        return subprocess.run([str(exe), '--no-ips', '--flash-size', '1' if args.flash == '128' else '0', str(game)], cwd=root, env=env).returncode
    finally:
        game.unlink()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
