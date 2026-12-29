"""Replay physical buttons from cold boot to Oak's Parcel on a production GBA build."""
import argparse
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def buttons():
    # Each token is key-mask:frames, or count x comma-separated runs.
    for token in (HERE / 'pallet_parcel.inputs').read_text().split():
        count, _, runs = token.rpartition('x')
        for _ in range(int(count or 1)):
            for run in runs.split(','):
                key, frames = map(int, run.split(':'))
                if not 0 <= key < 1024 or not 0 < frames <= 36000:
                    raise ValueError(run)
                yield key, frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    elf = args.build / 'pokefirered.elf'
    rom = args.build / 'pokefirered.gba'
    symbols = subprocess.check_output(['arm-none-eabi-nm', elf], text=True)
    addresses = {r[2]: int(r[0], 16) for line in symbols.splitlines() if len(r := line.split()) == 3}
    keys = ''.join(f'{key} {frames}\n' for key, frames in buttons())
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        exe = work / 'route'
        subprocess.run(['gcc', '-O2', HERE / 'route_player.c', '-o', exe, '-lmgba', '-lpng'], check=True)
        subprocess.run([exe, rom, work], input=keys, text=True, check=True, timeout=300)
        ewram = (work / 'ewram.bin').read_bytes()
        iwram = (work / 'iwram.bin').read_bytes()
        ptr = addresses['gSaveBlock1Ptr'] - 0x03000000
        save = int.from_bytes(iwram[ptr:ptr+4], 'little') - 0x02000000
        if not 0 <= save < len(ewram) - 0x1000:
            raise RuntimeError('Invalid save block')
        pos = ewram[save:save+6]
        flags = ewram[save+0xee0:save+0x1000]
        party = ewram[addresses['gPlayerPartyCount'] - 0x02000000]
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / 'parcel.png').write_bytes((work / 'screen.png').read_bytes())
        if pos != bytes([6, 0, 7, 0, 4, 3]) or party != 1 or not (flags[4] & 1 and flags[0x105] & 2):
            raise RuntimeError(f'Expected Oak lab after delivery, got {pos.hex()}, party={party}, flags={flags[4]:x}/{flags[0x105]:x}')
        print('PASS Oak lab after delivery, Pokedex and Exp Share unlocked')


if __name__ == '__main__':
    main()
