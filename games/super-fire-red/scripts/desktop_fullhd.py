"""Apply or restore the classic integer-scale desktop profile with the game closed."""
import argparse
import os
from pathlib import Path
import re

SETTINGS = {'fullscreen': 1, 'integerScale': 1, 'border': 0, 'widescreen': 0}


def apply(directory, restore=False):
    config = directory / 'firered-386.cfg'
    backup = directory / 'firered-386.cfg.before-fullhd'
    if restore:
        if not backup.exists():
            raise SystemExit('No saved profile to restore')
        backup.replace(config)
        return
    directory.mkdir(parents=True, exist_ok=True)
    data = config.read_bytes() if config.exists() else b''
    if not backup.exists():
        backup.write_bytes(data)
    for key, value in SETTINGS.items():
        pattern = rb'(?m)^' + key.encode() + rb'=[^\r\n]*'
        line = f'{key}={value}'.encode()
        if re.search(pattern, data):
            data = re.sub(pattern, line, data)
        else:
            data += (b'\n' if data and not data.endswith(b'\n') else b'') + line + b'\n'
    temp = config.with_suffix('.cfg.tmp-fullhd')
    temp.write_bytes(data)
    temp.replace(config)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    if os.getenv('FIRERED_PC_SAVE_DIR'):
        folder = Path(os.environ['FIRERED_PC_SAVE_DIR'])
    elif os.name == 'nt':
        folder = Path(os.environ['APPDATA']) / 'matheus013/firered-386'
    else:
        folder = Path(os.getenv('XDG_DATA_HOME') or Path.home() / '.local/share') / 'matheus013/firered-386'
    apply(folder, args.restore)
    print(folder / 'firered-386.cfg')
