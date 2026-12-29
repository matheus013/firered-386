"""Replay the exact local Viridian checkpoint after two losses to Sammy."""
from pathlib import Path
import argparse
import subprocess
import tempfile

from test_pallet_parcel import buttons, HERE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('checkpoint', type=Path, help='Private center79.sav from the Pallet campaign')
    args = parser.parse_args()
    rom = args.build / 'pokefirered.gba'
    symbols = subprocess.check_output(['arm-none-eabi-nm', args.build / 'pokefirered.elf'], text=True)
    addr = {r[2]: int(r[0], 16) for line in symbols.splitlines() if len(r := line.split()) == 3}
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        exe = work / 'route'
        subprocess.run(['gcc', '-O2', HERE / 'route_player.c', '-o', exe, '-lmgba', '-lpng'], check=True)
        save = work / 'resume.sav'
        save.write_bytes(args.checkpoint.read_bytes())
        trace = ''.join(f'{k} {f}\n' for k, f in buttons('pewter79.inputs'))
        for stage, keys in [('walk', trace), ('reload', '0 340\n' + '1 4\n0 8\n' * 120)]:
            subprocess.run([exe, rom, work, 'continue'], input=keys, text=True, check=True, timeout=180)
            ew = (work / 'ewram.bin').read_bytes()
            iw = (work / 'iwram.bin').read_bytes()
            ptr = addr['gSaveBlock1Ptr'] - 0x03000000
            block = int.from_bytes(iw[ptr:ptr+4], 'little') - 0x02000000
            pos = ew[block:block+6]
            count = ew[addr['gPlayerPartyCount'] - 0x02000000]
            if pos != bytes([7, 0, 4, 0, 6, 5]) or count != 5:
                raise RuntimeError(f'{stage} expected Pewter Center, got {pos.hex()}, party={count}')
            save.write_bytes((work / 'native-save.sav').read_bytes())
            print(f'PASS {stage} Pewter Center with five Pokemon')


if __name__ == '__main__':
    main()
