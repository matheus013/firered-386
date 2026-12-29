"""Two real desktop processes. Only change the lead species in disposable save copies."""
import os, sys, subprocess, time, struct
from pathlib import Path

def fixture(path, species):
    data = bytearray(path.read_bytes())
    assert len(data) == 131072
    keys = {}
    for sector in range(0, 28*4096, 4096):
        if struct.unpack_from('<H', data, sector+0xff4)[0] == 0:
            keys[sector // (14*4096)] = struct.unpack_from('<H', data, sector+0xf20)[0]
    for sector in range(0, 28*4096, 4096):
        if struct.unpack_from('<H', data, sector+0xff4)[0] != 1:
            continue
        mon = sector+0x38
        pid, ot = struct.unpack_from('<II', data, mon)
        offset = mon+32+12*int('000000112233112323132323'[pid%24])
        key = (pid ^ ot) & 65535
        old = struct.unpack_from('<H', data, offset)[0] ^ key
        check = struct.unpack_from('<H', data, mon+28)[0]
        struct.pack_into('<H', data, offset, species ^ key)
        struct.pack_into('<H', data, mon+28, (check + species - old) & 65535)
        struct.pack_into('<HH', data, sector+0x3b8, 365, 1 ^ keys[sector // (14*4096)])
        struct.pack_into('<HH', data, sector+0x54c, 133, 5 ^ keys[sector // (14*4096)])
        total = sum(struct.unpack_from('<992I', data, sector)) & 0xffffffff
        struct.pack_into('<H', data, sector+0xff6, (total + (total>>16)) & 65535)
    return data

def run(exe, save, mode, frames, base, drop=False):
    peers = []
    for index, address in enumerate(('host', '127.0.0.1')):
        d = base / str(index)
        d.mkdir(exist_ok=True, parents=True)
        (d/'firered-386.sav').write_bytes(fixture(save, 85 if mode == 2 else 25))
        keys = [(180,8),(300,8),(450,1),(800,1),(1100,2),(1300,1),(1600,2)]
        if mode == 1:
            keys.extend((i,2) for i in range(1800,frames,35))
        elif mode == 2:
            keys.extend((i,64) for i in range(1750,2550,60))
            keys.extend((i,1) for i in range(3100,min(frames,3600),30))
            keys.extend((i,2) for i in range(3600,frames,30))
        keys.extend((i,1) for i in range(1500,min(frames,2540),9) if mode == 3)
        if mode == 3:
            keys.extend((i,2) for i in range(2550,frames,30))
        (d/'keys').write_text(''.join(f'{i} {i+3} {k:x}\n' for i,k in keys))
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   GW_LAN=address, GW_LAN_PEER="127.0.0.1", GW_LAN_TEST=str(mode), FIRERED_PC_SAVE_DIR=str(d),
                   FIRERED_PC_TEST_FRAMES=str(1600 if drop and index else frames), FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_TEST_INPUT=str(d/'keys'), FIRERED_PC_SCREENSHOT=str(d/'screen.bmp'))
        with (d/'log').open('wb') as log:
            peers.append(subprocess.Popen([exe],env=env,cwd=d,stdout=log,stderr=subprocess.STDOUT))
        if not index: time.sleep(3 if os.name == 'nt' else 1)
    for i, p in enumerate(peers):
        print(i,p.wait(timeout=120))
        print((base/str(i)/'log').read_text(errors='replace')[-600:])
    for i,p in enumerate(peers):
        log = (base/str(i)/'log').read_text(errors='replace')
        assert p.returncode == 0 and f'LAN: player {i} mode {mode}' in log and 'LAN: tick 300' in log
        if drop:
            if i == 0:
                assert "Soft Reset called" in log and "LAN: field return" not in log
            else:
                assert "Native smoke test completed: 1600" in log
            assert (base/str(i)/"firered-386.sav").read_bytes() == fixture(save, 85 if mode == 2 else 25)
            continue
        assert 'Attempted to CpuFastSet to NULL' not in log, 'Invalid window cleanup'
        if frames >= (3000, 5000, 4000)[mode-1]:
            assert "LAN: closed at tick" in log and "LAN: field return" in log
        assert 'Soft Reset' not in log and (base/str(i)/'screen.bmp').exists()

if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),Path(sys.argv[5]).resolve(), "--drop" in sys.argv[6:])
