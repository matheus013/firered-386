"""Two production GBA instances via libmgba 0.10.2. Diagnostic entry in RAM only."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[1]
SYMBOLS = dict(PLAYER='gPlayerParty',ENEMY='gEnemyParty', COUNT='gPlayerPartyCount',
               ECNT='gEnemyPartyCount', SAVE1='gSaveBlock1Ptr', FIELD='CB2_Overworld', TRADEMENU='CB2_TradeMenu',
               OBJECTS='gObjectEvents', AVATAR='gPlayerAvatar', NEWGAME='CB2_NewGame', LOADMAP='CB2_LoadMap', MAIN='gMain', SAVE='gSaveBlock2Ptr', PLAYERS='gLinkPlayers',
               TEST='LinkTestScreen', STATUS='gLinkStatus', REMOTE='gReceivedRemoteLinkPlayers')


def party(data):
    sectors = [data[i:i+4096] for i in range(0, 28*4096, 4096)]
    valid = [s for s in sectors if s[4084:4086] == b'\x01\x00'
             and s[4088:4092] == bytes.fromhex("25200108")]
    block = max(valid, key=lambda s:int.from_bytes(s[4092:], 'little'))
    return [block[56+i*100:156+i*100] for i in range(block[52])]


def trade_test(runner, rom, folder, save, captures):
    mons = party(save.read_bytes())
    if len(mons) < 4 or len({mon[:4] for mon in mons[:4]}) != 4:
        raise ValueError('Four distinct eligible party members required')
    (folder/'parties.bin').write_bytes(mons[0]+mons[2]+mons[1]+mons[3])
    subprocess.run([runner, rom, 'trade'], cwd=folder, check=True, timeout=120)
    for player, indexes in enumerate(((1, 2), (0, 3)), 1):
        received = party((folder/f'p{player}.bin').read_bytes())
        if [mon[:8] for mon in received] != [mons[i][:8] for i in indexes]:
            raise ValueError(f'Player {player} flash PID/OT mismatch')
    if captures:
        from PIL import Image
        captures.mkdir(parents=True, exist_ok=True)
        for raw in folder.glob('trade-*.rgba'):
            frame = Image.frombytes('RGBA', (240,160), raw.read_bytes()).convert('RGB')
            frame.save(captures/(raw.stem+'.png'))
    print('PASS two-player cable trade, party PID/OT in both flash copies, disconnect')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, help='Directory of matching pokefirered.elf and .gba')
    parser.add_argument('--trade-save', type=Path, help='Read-only test fixture with four healthy Kanto mons')
    parser.add_argument('--captures', type=Path, help='Optional local directory for the trade screenshots')
    args = parser.parse_args()
    build = args.build or Path((GAME/'output/hack-build-path.txt').read_text().strip())
    rom = (build/'pokefirered.gba').resolve()
    symbols = subprocess.check_output(['arm-none-eabi-nm', build/'pokefirered.elf'], text=True)
    addresses = {parts[2]: int(parts[0], 16) for row in symbols.splitlines()
                 if len(parts := row.split()) == 3}
    defines = [f'-DADDR_{key}=0x{addresses[symbol]:x}' for key, symbol in SYMBOLS.items()]
    print('ROM', hashlib.sha256(rom.read_bytes()).hexdigest(), flush=True)
    with tempfile.TemporaryDirectory() as temp:
        runner = Path(temp)/'cable'
        subprocess.run(['gcc', '-O2', *defines, GAME/'scripts/link72_smoke.c', '-lmgba', '-o', runner],
                       check=True)
        if args.trade_save:
            trade_test(runner, rom, Path(temp), args.trade_save, args.captures)
        else:
            subprocess.run([runner, rom], cwd=temp, check=True, timeout=45)


if __name__ == '__main__':
    main()
