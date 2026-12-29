"""Package an IPS or BPS patch and ROM, validating the patch by reconstructing the ROM."""
from pathlib import Path
import hashlib
import shutil
import argparse
import subprocess
import tempfile
import re

root = Path(__file__).resolve().parents[3]
parser = argparse.ArgumentParser()
parser.add_argument('--version', default='v0.4.0-dev')
args = parser.parse_args()
if not re.fullmatch(r'(?:gworld-)?v\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?', args.version):
    parser.error('Invalid version')
out = root / 'games/super-fire-red/output' / 'release' / args.version
out.mkdir(parents=True, exist_ok=True)
baseline = (root / 'games/super-fire-red/output/baseline.gba').read_bytes()
modified = (root / 'games/super-fire-red/output/pokemon-g-world-dev.gba').read_bytes()
assert hashlib.sha1(baseline).hexdigest() == '41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc'
if len(modified) not in (0x1000000, 0x2000000):
    parser.error('Expected a 16 or 32 MiB GBA image')


def expanded_patch():
    flips = shutil.which('flips')
    if not flips:
        parser.error('Install Floating IPS (flips CLI) to package a 32 MiB image')
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        original, target = temp / 'base.gba', temp / 'target.gba'
        delta, rebuilt = temp / 'release.bps', temp / 'check.gba'
        original.write_bytes(baseline)
        target.write_bytes(modified)
        subprocess.run([flips, '--create', '--bps', original, target, delta], check=True)
        subprocess.run([flips, '--apply', delta, original, rebuilt], check=True)
        if rebuilt.read_bytes() != modified:
            raise ValueError('BPS reconstruction failed')
        return delta.read_bytes()


def ips_patch():
    patch = bytearray(b'PATCH')
    pos = 0
    while pos < len(modified):
        if baseline[pos] == modified[pos]:
            pos += 1
            continue
        start = pos
        if start == 0x454f46:  # The record offset must not be mistaken for EOF.
            start -= 1
        pos += 1
        while pos < len(modified) and pos - start < 65535 and baseline[pos] != modified[pos]:
            pos += 1
        patch.extend(start.to_bytes(3, 'big'))
        patch.extend((pos - start).to_bytes(2, 'big'))
        patch.extend(modified[start:pos])
    patch.extend(b'EOF')

    restored = bytearray(baseline)
    cursor = 5
    while patch[cursor:cursor + 3] != b'EOF':
        offset = int.from_bytes(patch[cursor:cursor + 3], 'big')
        length = int.from_bytes(patch[cursor + 3:cursor + 5], 'big')
        assert length > 0
        restored[offset:offset + length] = patch[cursor + 5:cursor + 5 + length]
        cursor += 5 + length
    assert bytes(restored) == modified, 'IPS reconstruction failed'
    return patch


extension = 'ips' if len(modified) == len(baseline) else 'bps'
patch = ips_patch() if extension == 'ips' else expanded_patch()
prefix = 'pokemon-g-world-' + args.version
other = 'bps' if extension == 'ips' else 'ips'
if (out / f'{prefix}.{other}').exists():
    parser.error('Use a new version to avoid mixing two patch formats')
(out / f'{prefix}.gba').write_bytes(modified)
(out / f'{prefix}.{extension}').write_bytes(patch)
shutil.copyfile(root / 'games/super-fire-red/patches/current.patch', out / f'{prefix}-source.patch')
readme_path = root / 'README.md'
readme = readme_path.read_text(encoding='utf-8-sig')

def release_link(match):
    link = match[2]
    if link.startswith(('#', 'http:', 'https:', 'mailto:', 'codex:')):
        return match[0]
    path, separator, fragment = link.partition('#')
    target = (readme_path.parent / path).resolve()
    relative = target.relative_to(root).as_posix()
    assert target.exists(), f'Missing documentation target: {relative}'
    if match[1].startswith('!'):
        url = 'https://raw.githubusercontent.com/matheus013/pokemon-g-world/' + args.version + '/' + relative
    else:
        url = 'https://github.com/matheus013/pokemon-g-world/blob/' + args.version + '/' + relative
    return match[1] + url + (separator + fragment if separator else '') + match[3]

readme = re.sub(r'(!?\[[^\]]*\]\()([^\s)]+)(\))', release_link, readme)
(out / 'LEIA-ME.md').write_text(readme, encoding='utf-8')
for guide in ('ENCOUNTERS.md', 'SPECIES_LOCATIONS.md'):
    shutil.copyfile(root / 'docs' / guide, out / guide)
files = sorted(p for p in out.iterdir() if p.name != 'SHA256SUMS.txt' and p.is_file())
(out / 'SHA256SUMS.txt').write_text(''.join(
    f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in files), encoding='utf-8')
print(f'{extension.upper()} verified against baseline; {len(patch)} bytes. Assets: {out}')
