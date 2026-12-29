"""Replay physical buttons from cold boot to Oak's Parcel on a production GBA build."""
import argparse
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def buttons(filename='pallet_parcel.inputs'):
    # Each token is key-mask:frames, or count x comma-separated runs.
    for token in (HERE / filename).read_text().split():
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
    parser.add_argument('--forest', action='store_true', help='Continue to Viridian Forest and reload the in-game save')
    args = parser.parse_args()
    elf = args.build / 'pokefirered.elf'
    rom = args.build / 'pokefirered.gba'
    symbols = subprocess.check_output(['arm-none-eabi-nm', elf], text=True)
    addresses = {r[2]: int(r[0], 16) for line in symbols.splitlines() if len(r := line.split()) == 3}
    keys = ''.join(f'{key} {frames}\n' for key, frames in buttons())
    if args.forest:
        keys += ''.join(f'{key} {frames}\n' for key, frames in buttons('forest.inputs'))
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        exe = work / 'route'
        subprocess.run(['gcc', '-O2', HERE / 'route_player.c', '-o', exe, '-lmgba', '-lpng'], check=True)
        subprocess.run([exe, rom, work], input=keys, text=True, check=True, timeout=300)
        def snapshot():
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
            base = addresses['gPlayerParty'] - 0x02000000
            identities = tuple(ewram[i:i+8] for i in range(base, base + party * 100, 100))
            return pos, party, flags, identities

        pos, party, flags, identities = snapshot()
        if args.forest:
            (args.out / 'forest.png').write_bytes((work / 'screen.png').read_bytes())
            if pos != bytes([39, 0, 56, 0, 1, 0]) or party != 3 or len(set(identities)) != 3:
                raise RuntimeError(f'Forest mismatch {pos.hex()} party={party}')
            (work / 'native-save.sav').rename(work / 'resume.sav')
            (work / 'state.bin').unlink()
            subprocess.run([exe, rom, work, 'continue'], input='0 340\n' + '1 4\n0 8\n' * 120,
                           text=True, check=True, timeout=60)
            (args.out / 'continue.png').write_bytes((work / 'screen.png').read_bytes())
            new_pos, count, after, restored = snapshot()
            if (new_pos, count, restored) != (pos, party, identities) or not (after[4] & 1 and after[0x105] & 2):
                raise RuntimeError(f'Continue mismatch {new_pos.hex()} party={count}')
            print('PASS Forest Continue, same party personalities and trainer IDs, Pokedex and Exp Share')
            return
        (args.out / 'parcel.png').write_bytes((work / 'screen.png').read_bytes())
        if pos != bytes([6, 0, 7, 0, 4, 3]) or party != 1 or not (flags[4] & 1 and flags[0x105] & 2):
            raise RuntimeError(f'Expected Oak lab after delivery, got {pos.hex()}, party={party}, flags={flags[4]:x}/{flags[0x105]:x}')
        print('PASS Oak lab after delivery, Pokedex and Exp Share unlocked')


if __name__ == '__main__':
    main()
