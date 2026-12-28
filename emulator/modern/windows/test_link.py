"""Windows: python test_link.py path/to/vba-modern.exe [--docker firered-coast]

Requires Pillow and ARM binutils (local or inside the specified container).
Uses TCP port 6478. Run only on an isolated machine with that port free.
"""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from PIL import Image


def assemble(work, container):
    source = Path(__file__).with_name('link_probe.s')
    rom = work / 'probe.gba'
    if container:
        command = ['docker', 'exec', '-i', container, 'sh', '-ec', '''
            cd "$(mktemp -d)"
            arm-none-eabi-as -mcpu=arm7tdmi -o probe.o -
            arm-none-eabi-objcopy -O binary probe.o probe.gba
            cat probe.gba
            rm probe.o probe.gba
            d=$PWD
            cd /
            rmdir "$d"
        ''']
        rom.write_bytes(subprocess.check_output(command, input=source.read_bytes()))
    else:
        obj = work / 'probe.o'
        subprocess.run(['arm-none-eabi-as', '-mcpu=arm7tdmi', source, '-o', obj], check=True)
        subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', obj, rom], check=True)
    return rom


def run(exe, container):
    with socket.socket() as check:
        check.bind(('0.0.0.0', 6478))
    work = Path(tempfile.mkdtemp(prefix='vba-link-test-'))
    print('Artifacts:', work, flush=True)
    rom = assemble(work, container)
    roles = {'server': ['0', '--linknum', '2'], 'client': ['1', '--linkaddr', '127.0.0.1']}
    with ExitStack() as stack:
        players = {}
        for role, options in roles.items():
            folder = work / role
            folder.mkdir()
            (folder / rom.name).write_bytes(rom.read_bytes())
            env = dict(os.environ, USERPROFILE=str(folder), SDL_VIDEODRIVER='dummy',
                       SDL_AUDIODRIVER='dummy', VBA_FRAMES='300', VBA_RESOLUTION='720',
                       VBA_FILTER='nearest', VBA_CAPTURE='probe.bmp')
            log = stack.enter_context((folder / 'test.log').open('wb'))
            args = [exe, '--link', *options, '--linktime', '1000', '--no-ips', rom.name]
            player = subprocess.Popen(args, cwd=folder, env=env, stdout=log,
                                      stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
            stack.callback(player.wait)
            stack.callback(player.kill)
            players[role] = player
            if role == 'server':
                time.sleep(0.5)
        for role, player in players.items():
            if player.wait(timeout=25) != 0:
                raise RuntimeError(f'{role} failed, see {work / role / "test.log"}')
    for role, header in [('server', (248, 248, 0)), ('client', (0, 0, 248))]:
        frame = Image.open(work / role / 'probe.bmp').convert('RGB')
        frame.save(work / role / 'probe.png')
        if (frame.size != (1280, 720) or frame.getpixel((640, 40)) != header
                or frame.getpixel((640, 360)) != (0, 248, 0)):
            raise RuntimeError(f'{role} did not verify all serial pairs')
        print(role, '16/16 serial pairs verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('--docker')
    args = parser.parse_args()
    run(args.exe.resolve(strict=True), args.docker)
